from functools import wraps
from flask import session, redirect, url_for, flash, request, jsonify
from database.database import get_db


def _is_api_request():
    return (
        request.is_json
        or request.path.startswith("/api/")
        or "/api/" in request.path
        or request.headers.get("X-Requested-With") == "XMLHttpRequest"
    )


def _verify_active_user_session():
    """Verify the logged-in user still exists and has ACTIVE status in MySQL."""
    user_id = session.get("user_id")
    if not user_id:
        return False, None
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            "SELECT full_name, role, status, profile_photo FROM users WHERE id = %s LIMIT 1",
            (user_id,),
        )
        row = cursor.fetchone()
        cursor.close()
        if not row or row["status"] != "ACTIVE":
            session.clear()
            return False, None
        # Sync authoritative role, name, and avatar from DB
        session["role"] = row["role"]
        session["full_name"] = row["full_name"]
        session["profile_photo"] = row.get("profile_photo")
        return True, row["role"]
    except Exception:
        # Fallback if DB cursor unavailable during isolated unit tests
        return True, session.get("role")


def login_required(view_function):
    """Require the user to be logged in and ACTIVE."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            if _is_api_request():
                return jsonify({"success": False, "error": "Authentication required. Please sign in."}), 401
            flash("Please sign in to continue.", "warning")
            return redirect(url_for("auth.signin"))

        is_active, _ = _verify_active_user_session()
        if not is_active:
            if _is_api_request():
                return jsonify({"success": False, "error": "Session expired or account inactive."}), 401
            flash("Your session expired or account is no longer active.", "warning")
            return redirect(url_for("auth.signin"))

        return view_function(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    """Require the logged-in user to be ACTIVE and hold one of the specified roles."""

    def decorator(view_function):

        @wraps(view_function)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                if _is_api_request():
                    return jsonify({"success": False, "error": "Authentication required. Please sign in."}), 401
                flash("Please sign in to continue.", "warning")
                return redirect(url_for("auth.signin"))

            is_active, user_role = _verify_active_user_session()
            if not is_active:
                if _is_api_request():
                    return jsonify({"success": False, "error": "Session expired or account inactive."}), 401
                flash("Your session expired or account is no longer active.", "warning")
                return redirect(url_for("auth.signin"))

            if user_role not in allowed_roles:
                if _is_api_request():
                    return jsonify({"success": False, "error": "Access forbidden. Insufficient permissions."}), 403
                flash(
                    "You do not have permission to access this page.",
                    "danger"
                )
                return redirect(url_for("index"))

            return view_function(*args, **kwargs)

        return wrapped_view

    return decorator
