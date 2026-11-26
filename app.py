import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, session, abort
from config import Config
from database.database import init_db
from utils.csrf import init_csrf

from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.employee import employee_bp
from routes.technician import technician_bp
from routes.chatbot import chatbot_bp
from routes.notifications import notifications_bp
from routes.reports import reports_bp
from routes.profile import profile_bp


# ============================================================
# CREATE FLASK APPLICATION
# ============================================================

app = Flask(__name__)
app.url_map.strict_slashes = False

# Load configuration
app.config.from_object(Config)
app.config["DEBUG"] = Config.DEBUG
app.config["PROPAGATE_EXCEPTIONS"] = False

# Initialize MySQL
init_db(app)

# Initialize CSRF Protection
init_csrf(app)

# Optimize JSON payloads for fast network transfer and minimal payload size
app.json.compact = True
app.json.sort_keys = False


# ============================================================
# REGISTER BLUEPRINTS
# ============================================================

app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(employee_bp)
app.register_blueprint(technician_bp)
app.register_blueprint(chatbot_bp)
app.register_blueprint(notifications_bp)
app.register_blueprint(reports_bp)
app.register_blueprint(profile_bp)


# ============================================================
# EXPOSED SENSITIVE FILE SHIELD & STRICT CORS PREFLIGHT
# ============================================================

@app.before_request
def block_sensitive_paths_and_cors():
    """Block probing for dotfiles, DBs, logs, or internal directories, and enforce CORS allowlist."""
    path_lower = request.path.lower()
    blocked_markers = ("/.env", "/.git", "/scratch/", "/models/", "/rag/", "/database/")
    blocked_exts = (".db", ".sqlite", ".sqlite3", ".log", ".pkl", ".bak", ".sql", ".pem", ".key")
    if any(marker in path_lower for marker in blocked_markers) or path_lower.endswith(blocked_exts):
        abort(404)

    # Strict CORS preflight: reject unauthorized cross-origin preflights
    origin = request.headers.get("Origin")
    if request.method == "OPTIONS" and origin:
        self_origin = request.host_url.rstrip("/")
        if origin != self_origin and origin not in Config.ALLOWED_ORIGINS:
            return jsonify({"success": False, "error": "CORS origin not allowed."}), 403


# ============================================================
# SECURITY HEADERS & CORS POLICY (OWASP Top 10 Hardening)
# ============================================================

@app.after_request
def apply_security_headers(response):
    """
    Apply defensive HTTP security headers and strict CORS policy to every response.
    """
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"

    # Strict CORS: allow only explicitly allowlisted origins (never wildcard '*')
    origin = request.headers.get("Origin")
    if origin:
        self_origin = request.host_url.rstrip("/")
        if origin == self_origin or origin in Config.ALLOWED_ORIGINS:
            response.headers["Access-Control-Allow-Origin"] = origin
            response.headers["Access-Control-Allow-Credentials"] = "true"
            response.headers["Access-Control-Allow-Headers"] = "Content-Type, X-CSRFToken, X-CSRF-Token"
            response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
            response.headers["Vary"] = "Origin"

    # Prevent caching of authenticated / sensitive HTML, JSON, or PDF responses
    if not request.path.startswith("/static/") and (session.get("user_id") or request.path.startswith("/auth/")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"

    if request.is_secure or Config.SESSION_COOKIE_SECURE:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

    # Content Security Policy (allows local assets, Bootstrap 5 CDN, Chart.js, Google Fonts)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
        "font-src 'self' data: https://cdn.jsdelivr.net https://fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'self'; "
        "object-src 'none';"
    )
    return response


# ============================================================
# ERROR HANDLERS (Information Disclosure Prevention)
# ============================================================

@app.errorhandler(400)
def bad_request_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": getattr(error, "description", "Bad request.")}), 400
    return render_template("base.html", error_title="400 - Bad Request", error_message=getattr(error, "description", "The server could not understand the request.")), 400


@app.errorhandler(403)
def forbidden_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "Access forbidden. Insufficient permissions."}), 403
    return render_template("base.html", error_title="403 - Access Forbidden", error_message="You do not have permission to access this resource."), 403


@app.errorhandler(404)
def not_found_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "Requested resource not found."}), 404
    return render_template("base.html", error_title="404 - Page Not Found", error_message="The page you requested does not exist."), 404


@app.errorhandler(413)
def payload_too_large_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "Request payload exceeds maximum allowed size."}), 413
    return render_template("base.html", error_title="413 - Payload Too Large", error_message="The submitted request exceeds the maximum allowed size."), 413


@app.errorhandler(429)
def rate_limit_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "Too many requests. Please slow down and try again shortly."}), 429
    return render_template("base.html", error_title="429 - Too Many Requests", error_message="Rate limit exceeded. Please wait before trying again."), 429


@app.errorhandler(500)
def internal_server_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "An internal server error occurred. Please try again later."}), 500
    return render_template("base.html", error_title="500 - Server Error", error_message="An internal server error occurred. Please try again later."), 500


# ============================================================
# HOME PAGE & TOP-LEVEL SHORTCUTS
# ============================================================

@app.route("/")
def index():
    return render_template("landing.html")


@app.route("/dashboard")
@app.route("/dashboard/")
def dashboard_shortcut():
    """Route /dashboard dynamically based on authenticated role."""
    role = session.get("role")
    if role == "ADMIN":
        return redirect(url_for("admin.dashboard"))
    elif role == "TECHNICIAN":
        return redirect(url_for("technician.dashboard"))
    elif role == "EMPLOYEE":
        return redirect(url_for("employee.dashboard"))
    return redirect(url_for("auth.signin"))


@app.route("/admin")
@app.route("/admin/")
def admin_shortcut():
    """Route /admin and /admin/ directly to the admin dashboard."""
    if session.get("role") == "ADMIN":
        return redirect(url_for("admin.dashboard"))
    return redirect(url_for("auth.signin"))


@app.route("/tickets")
@app.route("/tickets/")
def tickets_shortcut():
    """Route /tickets dynamically based on authenticated role."""
    role = session.get("role")
    if role == "ADMIN":
        return redirect(url_for("admin.tickets"))
    elif role == "TECHNICIAN":
        return redirect(url_for("technician.tickets"))
    elif role == "EMPLOYEE":
        return redirect(url_for("employee.tickets"))
    return redirect(url_for("auth.signin"))


@app.route("/reports")
@app.route("/reports/")
@app.route("/analytics")
@app.route("/analytics/")
def reports_shortcut():
    """Route /reports and /analytics directly to the reports index."""
    if session.get("role") == "ADMIN":
        return redirect(url_for("reports.index"))
    return redirect(url_for("auth.signin"))


@app.route("/employees")
@app.route("/employees/")
def employees_shortcut():
    if session.get("role") == "ADMIN":
        return redirect(url_for("admin.employees"))
    return redirect(url_for("auth.signin"))


@app.route("/technicians")
@app.route("/technicians/")
def technicians_shortcut():
    if session.get("role") == "ADMIN":
        return redirect(url_for("admin.technicians"))
    return redirect(url_for("auth.signin"))


@app.route("/knowledge-base")
@app.route("/knowledge-base/")
@app.route("/knowledgebase")
@app.route("/knowledgebase/")
@app.route("/kb")
@app.route("/kb/")
def kb_shortcut():
    if session.get("role") == "ADMIN":
        return redirect(url_for("admin.knowledge_base"))
    return redirect(url_for("auth.signin"))


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/health")
def health():
    return {
        "status": "ok"
    }


# ============================================================
# RUN APPLICATION
# ============================================================

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=int(os.getenv("PORT", "5000")),
        debug=Config.DEBUG
    )
