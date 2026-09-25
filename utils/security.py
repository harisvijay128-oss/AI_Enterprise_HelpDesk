"""
Security utilities: Password hashing, strength validation, and brute-force throttling.
"""

import re
import time
from werkzeug.security import generate_password_hash, check_password_hash


# In-memory storage for login attempt throttling:
# Format: { identifier_key: [timestamp1, timestamp2, ...] }
_FAILED_LOGIN_ATTEMPTS = {}
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_WINDOW_SECONDS = 300  # 5 minutes


def hash_password(password):
    """Create a secure password hash using PBKDF2/SHA256."""
    return generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)


def verify_password(password_hash, password):
    """Verify a plain password against its hash in constant time."""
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