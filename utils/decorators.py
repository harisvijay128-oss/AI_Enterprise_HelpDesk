from functools import wraps
from flask import session, redirect, url_for, flash, request, jsonify


def login_required(view_function):
    """Require the user to be logged in."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            # For JSON/AJAX API requests, return 401 Unauthorized instead of redirecting
            if request.is_json or request.path.startswith("/api/") or "/api/" in request.path or request.headers.get("X-Requested-With") == "XMLHttpRequest":
                return jsonify({"success": False, "error": "Authentication required. Please sign in."}), 401
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.signin"))

        return view_function(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    """Require the logged-in user to have one of the specified roles."""

    def decorator(view_function):

        @wraps(view_function)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                if request.is_json or request.path.startswith("/api/") or "/api/" in request.path or request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"success": False, "error": "Authentication required. Please sign in."}), 401
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("auth.signin"))

            user_role = session.get("role")

            if user_role not in allowed_roles:
                if request.is_json or request.path.startswith("/api/") or "/api/" in request.path or request.headers.get("X-Requested-With") == "XMLHttpRequest":
                    return jsonify({"success": False, "error": "Access forbidden. Insufficient permissions."}), 403
                flash(
                    "You do not have permission to access this page.",
                    "danger"
                )
                return redirect(url_for("index"))

            return view_function(*args, **kwargs)

        return wrapped_view

    return decorator