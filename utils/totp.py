"""RFC 6238 TOTP (Time-based One-Time Password) helpers using Python's standard library."""
import base64
import hashlib
import hmac
import secrets
import struct
import time
from urllib.parse import quote


def generate_totp_secret() -> str:
    """Generate a 160-bit Base32 secret suitable for authenticator apps."""
    return base64.b32encode(secrets.token_bytes(20)).decode("ascii").rstrip("=")


def _totp_at(secret: str, counter: int, digits: int = 6) -> str:
    padded = secret.strip().upper()
    padded += "=" * ((8 - len(padded) % 8) % 8)
    key = base64.b32decode(padded, casefold=True)
    msg = struct.pack(">Q", counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code_int = struct.unpack(">I", digest[offset : offset + 4])[0] & 0x7FFFFFFF
    return str(code_int % (10 ** digits)).zfill(digits)


def verify_totp(secret: str, code: str, window: int = 1, interval: int = 30) -> bool:
    """Verify a 6-digit TOTP code allowing +-window time steps."""
    if not secret or not code:
        return False
    clean_code = "".join(ch for ch in code.strip() if ch.isdigit())
    if len(clean_code) != 6:
        return False
    current_step = int(time.time() // interval)
    for offset in range(-window, window + 1):
        expected = _totp_at(secret, current_step + offset)
        if hmac.compare_digest(expected, clean_code):
            return True
    return False


def get_totp_uri(username: str, secret: str, issuer: str = "TradeApps Hub") -> str:
    """Build a standard otpauth:// provisioning URI for authenticator apps."""
    label = quote(f"{issuer}:{username}")
    return f"otpauth://totp/{label}?secret={quote(secret)}&issuer={quote(issuer)}&digits=6&period=30"
