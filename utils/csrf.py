"""
Cross-Site Request Forgery (CSRF) Protection Module.

Provides:
- Cryptographically secure per-session CSRF token generation
- Jinja2 template context helper `csrf_token()`
- Automatic validation for state-changing HTTP methods (POST, PUT, PATCH, DELETE)
- Support for HTML form submissions and AJAX/fetch requests via `X-CSRFToken` header
"""

import hmac
import secrets
from functools import wraps
from flask import abort, g, jsonify, request, session


CSRF_SESSION_KEY = "_csrf_token"
EXEMPT_ENDPOINTS = {
    "health",
    "static",
}


def generate_csrf_token():
    """
    Generate or retrieve a cryptographically secure CSRF token for the session.
    """
    if CSRF_SESSION_KEY not in session:
        session[CSRF_SESSION_KEY] = secrets.token_hex(32)
    return session[CSRF_SESSION_KEY]


def validate_csrf_token(token):
    """
    Constant-time comparison of candidate token against current session CSRF token.
    """
    if not token or not isinstance(token, str):
        return False
    expected = session.get(CSRF_SESSION_KEY)
    if not expected:
        return False
    return hmac.compare_digest(expected, token)


def init_csrf(app):
    """
    Register CSRF template helper and global request validation on the Flask application.
    """
    # Context processor making csrf_token() available in all templates
    @app.context_processor
    def inject_csrf_token():
        return dict(csrf_token=generate_csrf_token)

    # Global before_request validator
    @app.before_request
    def check_csrf():
        # Only validate state-changing methods
        if request.method not in {"POST", "PUT", "PATCH", "DELETE"}:
            return

        # Exempt static assets and health check
        if request.endpoint in EXEMPT_ENDPOINTS or request.path.startswith("/static/"):
            return

        # Allow tests to bypass CSRF unless explicitly testing CSRF
        if app.config.get("TESTING") and not app.config.get("CSRF_ENABLED_IN_TESTS", False):
            return

        # 1. Check form field
        token = request.form.get("csrf_token")

        # 2. Check HTTP header for AJAX / Fetch requests
        if not token:
            token = request.headers.get("X-CSRFToken") or request.headers.get("X-CSRF-Token")

        # 3. Check JSON payload if present
        if not token and request.is_json:
            data = request.get_json(silent=True)
            if isinstance(data, dict):
                token = data.get("csrf_token")

        if not token or not validate_csrf_token(token):
            if request.is_json or request.path.startswith("/chatbot/") or request.path.startswith("/notifications/") or "/api/" in request.path:
                response = jsonify({
                    "success": False,
                    "error": "CSRF validation failed. Invalid or missing security token."
                })
                response.status_code = 400
                return response
            abort(400, description="CSRF validation failed. Please refresh the page and try again.")
