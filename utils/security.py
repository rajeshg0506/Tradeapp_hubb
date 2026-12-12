from collections import defaultdict
from functools import wraps
import hashlib
import secrets
import threading
import time
from typing import Optional
from urllib.parse import urlparse

from flask import abort, current_app, redirect, request, session, url_for
import redis

_RATE_BUCKETS: dict[str, list[float]] = defaultdict(list)
_RATE_LOCK = threading.Lock()
_DEDUPE_CACHE: dict[str, float] = {}
_REDIS_CLIENTS: dict[str, Optional[redis.Redis]] = {}


def _get_redis_client() -> Optional[redis.Redis]:
    """Return a Redis client if REDIS_URL is configured and reachable, else None."""
    if current_app.config.get("TESTING"):
        return None
    url = (current_app.config.get("REDIS_URL") or "").strip()
    if not url or url.startswith("memory://"):
        return None
    if url not in _REDIS_CLIENTS:
        try:
            client = redis.Redis.from_url(url, decode_responses=True, socket_connect_timeout=1.5, socket_timeout=1.5)
            client.ping()
            _REDIS_CLIENTS[url] = client
        except Exception as exc:
            current_app.logger.warning("Redis unavailable (%s); falling back to in-memory limiter.", exc)
            _REDIS_CLIENTS[url] = None
    return _REDIS_CLIENTS[url]


def get_client_ip() -> str:
    """Return trusted client IP populated by ProxyFix (never raw X-Forwarded-For)."""
    return request.remote_addr or "unknown"


def generate_csrf_token() -> str:
    """Generate or retrieve a per-session CSRF token."""
    if "_csrf_token" not in session:
        session["_csrf_token"] = secrets.token_urlsafe(32)
    return session["_csrf_token"]


def validate_csrf_token(token: str | None = None) -> bool:
    """Constant-time validation of the submitted CSRF token."""
    expected = session.get("_csrf_token")
    if not expected:
        return False
    submitted = token if token is not None else (
        request.form.get("csrf_token") or request.headers.get("X-CSRF-Token")
    )
    if not submitted:
        return False
    return secrets.compare_digest(str(expected), str(submitted))


def require_csrf() -> None:
    """Abort with 400 if CSRF validation fails."""
    if not validate_csrf_token():
        abort(400, description="Invalid or missing CSRF token.")


def require_csrf_or_same_origin() -> None:
    """
    Allow requests that carry a valid CSRF token OR explicitly match same-origin
    Origin/Referer headers (used by sendBeacon / fetch engagement endpoints).
    """
    if validate_csrf_token():
        return
    origin = request.headers.get("Origin")
    referer = request.headers.get("Referer")
    expected_host = request.host
    if origin:
        parsed = urlparse(origin)
        if parsed.netloc == expected_host:
            return
    if referer:
        parsed = urlparse(referer)
        if parsed.netloc == expected_host:
            return
    abort(403, description="Cross-origin or unverified request rejected.")


def admin_required(view_func):
    """Protect admin routes so unauthenticated visitors are redirected to login."""
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin.login", next=request.path))
        return view_func(*args, **kwargs)
    return wrapped


def _check_rate_limit_redis(client: redis.Redis, bucket_key: str, max_requests: int, window_seconds: int) -> bool:
    now = time.time()
    cutoff = now - window_seconds
    member = f"{now}:{secrets.token_hex(4)}"
    pipe = client.pipeline()
    pipe.zremrangebyscore(bucket_key, 0, cutoff)
    pipe.zcard(bucket_key)
    pipe.zadd(bucket_key, {member: now})
    pipe.expire(bucket_key, window_seconds + 5)
    results = pipe.execute()
    existing_count = int(results[1])
    if existing_count >= max_requests:
        client.zrem(bucket_key, member)
        return False
    return True


def _check_rate_limit_memory(bucket_key: str, max_requests: int, window_seconds: int) -> bool:
    now = time.monotonic()
    cutoff = now - window_seconds
    with _RATE_LOCK:
        timestamps = [ts for ts in _RATE_BUCKETS[bucket_key] if ts > cutoff]
        if len(timestamps) >= max_requests:
            _RATE_BUCKETS[bucket_key] = timestamps
            return False
        timestamps.append(now)
        _RATE_BUCKETS[bucket_key] = timestamps
        return True


def rate_limit(max_requests: int = 10, window_seconds: int = 60, key_prefix: str = "global"):
    """Sliding-window rate limiter backed by Redis (with in-memory fallback for tests/dev)."""
    def decorator(view_func):
        @wraps(view_func)
        def wrapped(*args, **kwargs):
            if current_app.config.get("DISABLE_RATE_LIMIT"):
                return view_func(*args, **kwargs)
            bucket_key = f"rl:{key_prefix}:{get_client_ip()}"
            rclient = _get_redis_client()
            allowed = (
                _check_rate_limit_redis(rclient, bucket_key, max_requests, window_seconds)
                if rclient is not None
                else _check_rate_limit_memory(bucket_key, max_requests, window_seconds)
            )
            if not allowed:
                abort(429, description="Too many requests. Please wait a moment and try again.")
            return view_func(*args, **kwargs)
        return wrapped
    return decorator


def should_count_engagement(kind: str, app_id: int, ttl_seconds: int = 1800) -> bool:
    """
    Dedupe view/click events per session/IP per app for 30 minutes (1800s).
    Returns True if this event should be counted, False if already counted recently.
    """
    if "_tah_visitor_id" not in session:
        session["_tah_visitor_id"] = secrets.token_hex(12)
    visitor_token = f"{session['_tah_visitor_id']}:{get_client_ip()}"
    digest = hashlib.sha256(visitor_token.encode("utf-8")).hexdigest()[:20]
    key = f"eng:{kind}:{app_id}:{digest}"

    rclient = _get_redis_client()
    if rclient is not None:
        return bool(rclient.set(key, "1", nx=True, ex=ttl_seconds))

    now = time.monotonic()
    with _RATE_LOCK:
        # Prune expired entries opportunistically
        expired = [k for k, exp in _DEDUPE_CACHE.items() if exp <= now]
        for k in expired:
            _DEDUPE_CACHE.pop(k, None)
        if key in _DEDUPE_CACHE:
            return False
        _DEDUPE_CACHE[key] = now + ttl_seconds
        return True


def reset_rate_limits() -> None:
    """Helper for automated tests."""
    with _RATE_LOCK:
        _RATE_BUCKETS.clear()
        _DEDUPE_CACHE.clear()
    _REDIS_CLIENTS.clear()
