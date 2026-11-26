"""
Security utilities: Password hashing, strength validation, input sanitization,
CSV formula neutralization, secret masking, and sliding-window rate limiting.
"""

import re
import time
from collections import defaultdict
from werkzeug.security import generate_password_hash, check_password_hash


# In-memory storage for login attempt throttling:
# Format: { identifier_key: [timestamp1, timestamp2, ...] }
_FAILED_LOGIN_ATTEMPTS = {}
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_WINDOW_SECONDS = 300  # 5 minutes

# General sliding-window rate limit buckets:
# Format: { bucket_name: { key: [timestamp1, ...] } }
_RATE_LIMIT_BUCKETS = defaultdict(dict)

_SCRIPT_TAG_RE = re.compile(r"<\s*script[^>]*>.*?<\s*/\s*script\s*>", re.IGNORECASE | re.DOTALL)
_HTML_EVENT_RE = re.compile(r"\bon\w+\s*=", re.IGNORECASE)
_JS_PROTO_RE = re.compile(r"javascript\s*:", re.IGNORECASE)
_CTRL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def hash_password(password):
    """Create a secure password hash using PBKDF2/SHA256."""
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash, password):
    """Verify a plain password against its hash in constant time."""
    if not password_hash or not password:
        return False
    return check_password_hash(password_hash, password)


def validate_password_strength(password):
    """
    Enforce enterprise password complexity requirements:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one numeric digit
    - At least one special character
    """
    if not password or len(password) < 8:
        return False, "Password must be at least 8 characters long."

    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter (A-Z)."

    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter (a-z)."

    if not re.search(r"\d", password):
        return False, "Password must contain at least one digit (0-9)."

    if not re.search(r"[@$!%*?&#^_\-+=\[\]{}|:;\"'<>,.~`]", password):
        return False, "Password must contain at least one special character (e.g. @$!%*?&#)."

    return True, "Password meets complexity requirements."


def sanitize_text(value, max_length=2000):
    """
    Sanitize user-supplied text inputs:
    - Strip null bytes and unsafe ASCII control characters
    - Strip embedded <script> blocks, inline JS event handlers, and javascript: URIs
    - Trim whitespace and enforce maximum character length
    """
    if value is None:
        return ""
    text = str(value)
    text = _CTRL_CHARS_RE.sub("", text)
    text = _SCRIPT_TAG_RE.sub("", text)
    text = _JS_PROTO_RE.sub("", text)
    text = _HTML_EVENT_RE.sub("", text)
    text = text.strip()
    if max_length and len(text) > max_length:
        text = text[:max_length]
    return text


def sanitize_csv_cell(value):
    """
    Prevent CSV/Excel Formula Injection (CWE-1236).
    Prefixes leading formula trigger characters with a single quote.
    """
    if value is None:
        return ""
    s = str(value)
    if s and s[0] in ("=", "+", "-", "@", "\t", "\r"):
        return f"'{s}"
    return s


def mask_secret(value, visible_prefix=4):
    """Mask sensitive tokens or API keys before logging."""
    if not value:
        return "<unset>"
    s = str(value)
    if len(s) <= visible_prefix:
        return "***"
    return f"{s[:visible_prefix]}***"


def check_rate_limit(bucket, key, max_requests=30, window_seconds=60):
    """
    Generic sliding-window rate limiter for API, OTP, signup, and chatbot endpoints.
    Returns:
        (is_allowed: bool, retry_after_seconds: int)
    """
    now = time.time()
    bucket_store = _RATE_LIMIT_BUCKETS[bucket]
    timestamps = bucket_store.get(key, [])
    recent = [ts for ts in timestamps if now - ts < window_seconds]

    if len(recent) >= max_requests:
        bucket_store[key] = recent
        wait = int(window_seconds - (now - recent[0]))
        return False, max(1, wait)

    recent.append(now)
    bucket_store[key] = recent
    return True, 0


def check_login_rate_limit(key):
    """
    Check whether an IP or email identifier is currently throttled due to excessive failed attempts.
    Returns:
        (is_allowed: bool, wait_seconds: int)
    """
    now = time.time()
    attempts = _FAILED_LOGIN_ATTEMPTS.get(key, [])
    # Prune attempts outside the lockout window
    recent_attempts = [ts for ts in attempts if now - ts < LOCKOUT_WINDOW_SECONDS]
    _FAILED_LOGIN_ATTEMPTS[key] = recent_attempts

    if len(recent_attempts) >= MAX_LOGIN_ATTEMPTS:
        oldest_recent = recent_attempts[0]
        remaining = int(LOCKOUT_WINDOW_SECONDS - (now - oldest_recent))
        return False, max(1, remaining)

    return True, 0


def record_failed_login(key):
    """Record a failed login attempt for the given identifier."""
    now = time.time()
    attempts = _FAILED_LOGIN_ATTEMPTS.get(key, [])
    attempts.append(now)
    _FAILED_LOGIN_ATTEMPTS[key] = [ts for ts in attempts if now - ts < LOCKOUT_WINDOW_SECONDS]


def reset_login_attempts(key):
    """Reset failed login attempts upon successful authentication."""
    _FAILED_LOGIN_ATTEMPTS.pop(key, None)
