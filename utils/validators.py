import ipaddress
import re
import socket
import threading
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

import requests
import urllib3

_PIN_LOCAL = threading.local()
_ORIG_URLLIB3_CREATE_CONN = urllib3.util.connection.create_connection


def _pin_aware_create_connection(address, *args, **kwargs):
    pinned_ip = getattr(_PIN_LOCAL, "pinned_ip", None)
    if pinned_ip:
        _host, port = address
        return _ORIG_URLLIB3_CREATE_CONN((pinned_ip, port), *args, **kwargs)
    return _ORIG_URLLIB3_CREATE_CONN(address, *args, **kwargs)


urllib3.util.connection.create_connection = _pin_aware_create_connection

ALLOWED_PLATFORMS = ("Android", "iOS", "Windows", "macOS", "Web")
ALLOWED_VERIFICATION_STATUSES = ("verified", "pending", "needs_review", "broken", "unverified")
ALLOWED_PRICING_MODELS = ("Free", "Freemium", "Discount Broker", "Full-Service Broker", "Subscription")
ALLOWED_REGIONS = ("India", "Global", "US & Global")


def slugify(text: str) -> str:
    """Convert text to an SEO-friendly URL slug."""
    cleaned = re.sub(r"[^a-zA-Z0-9\s-]", "", (text or "").strip().lower())
    cleaned = re.sub(r"[\s_-]+", "-", cleaned).strip("-")
    return cleaned or "item"


def is_valid_http_url(url: str) -> bool:
    """Validate that a URL is well-formed and uses http or https."""
    if not url or not isinstance(url, str):
        return False
    url = url.strip()
    if len(url) > 500:
        return False
    try:
        parsed = urlparse(url)
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    if not parsed.netloc or ("." not in parsed.netloc and not parsed.netloc.startswith("localhost")):
        return False
    if any(ch.isspace() for ch in url):
        return False
    return True


def resolve_safe_public_ip(url: str) -> tuple[bool, str | None, str | None]:
    """
    SSRF guard for outbound link checks:
    Requires valid http/https URL, rejects internal hostnames, resolves DNS,
    and returns (True, pinned_public_ip, None) only if every resolved IP is globally routable.
    """
    if not is_valid_http_url(url):
        return False, None, "Invalid HTTP/HTTPS URL"

    parsed = urlparse(url.strip())
    hostname = parsed.hostname
    if not hostname:
        return False, None, "Missing hostname"

    lower_host = hostname.lower()
    if lower_host in ("localhost", "127.0.0.1", "::1", "0.0.0.0") or lower_host.endswith(".local"):
        return False, None, "Blocked internal/local hostname"

    try:
        ip_obj = ipaddress.ip_address(hostname)
        if not ip_obj.is_global:
            return False, None, f"Blocked non-public IP address ({ip_obj})"
        return True, str(ip_obj), None
    except ValueError:
        try:
            addr_info = socket.getaddrinfo(hostname, parsed.port or (443 if parsed.scheme == "https" else 80))
        except socket.gaierror as exc:
            return False, None, f"DNS resolution failed: {exc}"

        if not addr_info:
            return False, None, "No DNS records found"

        pinned_ip = None
        for entry in addr_info:
            ip_str = entry[4][0].split("%")[0]
            try:
                ip_obj = ipaddress.ip_address(ip_str)
                if not ip_obj.is_global:
                    return False, None, f"Blocked non-public resolved IP ({ip_obj})"
                if pinned_ip is None:
                    pinned_ip = str(ip_obj)
            except ValueError:
                return False, None, "Invalid resolved IP address"

        return True, pinned_ip, None


def is_safe_public_url(url: str) -> tuple[bool, str | None]:
    """Boolean wrapper around resolve_safe_public_ip."""
    safe, _ip, err = resolve_safe_public_ip(url)
    return safe, err


def is_valid_email(email: str) -> bool:
    """Basic structural validation for email addresses."""
    if not email or len(email) > 150:
        return False
    return bool(re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email.strip()))


def allowed_logo_file(filename: str, allowed_extensions: set[str]) -> bool:
    """Check whether an uploaded logo filename has an allowed extension."""
    if not filename or "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in allowed_extensions


def sanitize_svg_bytes(raw_bytes: bytes) -> tuple[bytes | None, str | None]:
    """
    Sanitize an uploaded SVG image by rejecting DOCTYPE/ENTITY declarations,
    stripping dangerous elements (script, foreignObject, iframe, object, embed),
    stripping on* event handlers, and rejecting javascript:/data:text/html URIs.
    """
    try:
        text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        return None, "Uploaded SVG must be valid UTF-8 text."

    lower_text = text.lower()
    if "<!doctype" in lower_text or "<!entity" in lower_text:
        return None, "SVG files containing DOCTYPE or ENTITY declarations are not permitted."

    try:
        root = ET.fromstring(text)
    except ET.ParseError:
        return None, "Uploaded SVG is malformed XML."

    root_tag = root.tag.split("}")[-1].lower()
    if root_tag != "svg":
        return None, "Uploaded SVG root element must be <svg>."

    forbidden_tags = {"script", "foreignobject", "iframe", "object", "embed", "audio", "video"}

    def _clean_element(elem: ET.Element) -> None:
        # Remove forbidden child elements
        for child in list(elem):
            local = child.tag.split("}")[-1].lower()
            if local in forbidden_tags:
                elem.remove(child)
            else:
                _clean_element(child)

        # Strip event handlers and unsafe hrefs
        for attr_name in list(elem.attrib.keys()):
            local_attr = attr_name.split("}")[-1].lower()
            val = (elem.attrib.get(attr_name) or "").strip()
            if local_attr.startswith("on"):
                del elem.attrib[attr_name]
            elif local_attr in ("href", "src", "xlink:href"):
                val_low = re.sub(r"\s+", "", val).lower()
                if val_low.startswith("javascript:") or val_low.startswith("vbscript:") or val_low.startswith("data:text/html"):
                    del elem.attrib[attr_name]

    _clean_element(root)
    cleaned_bytes = ET.tostring(root, encoding="utf-8", xml_declaration=False)
    return cleaned_bytes, None


def _request_with_pinned_ip(method: str, url: str, pinned_ip: str, headers: dict, timeout: int) -> requests.Response:
    """
    Execute a single non-redirecting HTTP request pinning the TCP connection to pinned_ip
    in a thread-local context while keeping Host header and TLS SNI/certificate verification intact.
    """
    _PIN_LOCAL.pinned_ip = pinned_ip
    try:
        return requests.request(
            method=method,
            url=url,
            headers=headers,
            timeout=timeout,
            allow_redirects=False,
            stream=True,
        )
    finally:
        _PIN_LOCAL.pinned_ip = None


def check_live_url(url: str, timeout: int = 8, max_redirects: int = 5) -> dict:
    """
    Perform an explicit SSRF-safe live HTTP check on an official URL.
    Validates every redirect hop and pins the resolved public IP per hop to prevent DNS rebinding.
    Never marks a link verified automatically on save.
    """
    current_url = (url or "").strip()
    headers = {"User-Agent": "TradeAppsHub-LinkVerifier/1.0"}

    for _hop in range(max_redirects + 1):
        safe, pinned_ip, err = resolve_safe_public_ip(current_url)
        if not safe or not pinned_ip:
            return {"reachable": False, "status_code": None, "final_url": None, "error": err or "Blocked URL"}

        try:
            resp = _request_with_pinned_ip("HEAD", current_url, pinned_ip, headers, timeout)
            if resp.status_code in (403, 405):
                resp.close()
                resp = _request_with_pinned_ip("GET", current_url, pinned_ip, headers, timeout)

            status_code = resp.status_code
            location = resp.headers.get("Location")
            resp.close()

            if status_code in (301, 302, 303, 307, 308) and location:
                current_url = urljoin(current_url, location)
                continue

            reachable = 200 <= status_code < 400
            return {
                "reachable": reachable,
                "status_code": status_code,
                "final_url": current_url,
                "error": None if reachable else f"HTTP {status_code}",
            }
        except requests.RequestException as exc:
            return {"reachable": False, "status_code": None, "final_url": None, "error": str(exc)}

    return {"reachable": False, "status_code": None, "final_url": None, "error": "Too many redirects"}
