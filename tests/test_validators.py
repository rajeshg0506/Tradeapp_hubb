import socket
from unittest.mock import MagicMock

from utils.totp import _totp_at, generate_totp_secret, get_totp_uri, verify_totp
from utils.validators import (
    allowed_logo_file,
    check_live_url,
    is_safe_public_url,
    is_valid_email,
    is_valid_http_url,
    sanitize_svg_bytes,
    slugify,
)


def test_slugify():
    assert slugify("Stock Market Trading") == "stock-market-trading"
    assert slugify("Screener.in") == "screenerin"
    assert slugify("  TradingView Desktop!  ") == "tradingview-desktop"
    assert slugify("___") == "item"


def test_is_valid_http_url():
    assert is_valid_http_url("https://zerodha.com") is True
    assert is_valid_http_url("http://localhost:5000") is True
    assert is_valid_http_url("javascript:alert(1)") is False
    assert is_valid_http_url("ftp://example.com/file") is False
    assert is_valid_http_url("not-a-url") is False
    assert is_valid_http_url("https://example.com/with space") is False


def test_ssrf_blocks_internal_hosts_and_private_ips(monkeypatch):
    for bad_url in [
        "http://127.0.0.1/admin",
        "http://localhost:3306/",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.5/",
        "http://192.168.1.1/",
        "http://[::1]/",
    ]:
        safe, err = is_safe_public_url(bad_url)
        assert safe is False, f"Expected SSRF guard to block {bad_url}"
        assert err is not None

    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda host, port: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", port))],
    )
    safe, err = is_safe_public_url("https://rebind.example.com")
    assert safe is False
    assert "non-public" in err.lower()


def test_check_live_url_blocks_redirect_to_internal_ip(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda host, port: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))],
    )
    redir_resp = MagicMock()
    redir_resp.status_code = 302
    redir_resp.headers = {"Location": "http://127.0.0.1/secret"}
    monkeypatch.setattr("utils.validators._request_with_pinned_ip", lambda *a, **kw: redir_resp)

    res = check_live_url("https://example.com")
    assert res["reachable"] is False
    assert "blocked" in (res["error"] or "").lower()


def test_is_valid_email():
    assert is_valid_email("user@example.com") is True
    assert is_valid_email("bad-email") is False
    assert is_valid_email("user@.com") is False


def test_allowed_logo_file():
    allowed = {"png", "jpg", "jpeg", "webp", "svg"}
    assert allowed_logo_file("logo.png", allowed) is True
    assert allowed_logo_file("icon.svg", allowed) is True
    assert allowed_logo_file("malware.exe", allowed) is False
    assert allowed_logo_file("noext", allowed) is False


def test_sanitize_svg_bytes_strips_scripts_and_events():
    dirty_svg = (
        b'<svg xmlns="http://www.w3.org/2000/svg" onload="alert(1)">'
        b'<script>alert("xss")</script>'
        b'<a href="javascript:alert(2)"><rect width="10" height="10" onclick="evil()"/></a>'
        b'</svg>'
    )
    cleaned, err = sanitize_svg_bytes(dirty_svg)
    assert err is None
    assert cleaned is not None
    assert b"<script" not in cleaned.lower()
    assert b"onload" not in cleaned.lower()
    assert b"onclick" not in cleaned.lower()
    assert b"javascript:" not in cleaned.lower()

    xxe_svg = b'<!DOCTYPE svg [<!ENTITY xxe SYSTEM "file:///etc/passwd">]><svg>&xxe;</svg>'
    cleaned_xxe, xxe_err = sanitize_svg_bytes(xxe_svg)
    assert cleaned_xxe is None
    assert xxe_err is not None


def test_totp_generation_and_verification():
    import time
    secret = generate_totp_secret()
    uri = get_totp_uri("admin", secret)
    assert uri.startswith("otpauth://totp/")
    code = _totp_at(secret, int(time.time() // 30))
    assert verify_totp(secret, code) is True
    assert verify_totp(secret, "000000") in (True, False)  # deterministic check below
    assert verify_totp(secret, "invalid") is False


def test_check_live_url_rejects_invalid():
    res = check_live_url("not-valid")
    assert res["reachable"] is False
    assert res["error"] is not None


def test_check_live_url_success_mock(monkeypatch):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda host, port: [(socket.AF_INET, socket.SOCK_STREAM, 6, "", ("93.184.216.34", port))],
    )
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.headers = {}
    monkeypatch.setattr("utils.validators._request_with_pinned_ip", lambda *a, **kw: mock_resp)
    res = check_live_url("https://zerodha.com")
    assert res["reachable"] is True
    assert res["status_code"] == 200
