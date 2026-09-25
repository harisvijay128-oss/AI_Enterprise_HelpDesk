from flask import Flask, render_template, request, jsonify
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


# ============================================================
# CREATE FLASK APPLICATION
# ============================================================

app = Flask(__name__)

# Load configuration
app.config.from_object(Config)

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


# ============================================================
# SECURITY HEADERS (OWASP Top 10 Hardening)
# ============================================================

@app.after_request
def apply_security_headers(response):
    """
    Apply defensive HTTP security headers to every response.
    """
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "geolocation=(), camera=(), microphone=()"

    # Content Security Policy (allows local assets, Bootstrap 5 CDN, Chart.js, Google Fonts)
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net https://fonts.googleapis.com; "
        "font-src 'self' data: https://cdn.jsdelivr.net https://fonts.gstatic.com; "
        "img-src 'self' data: https:; "
        "connect-src 'self';"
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


@app.errorhandler(500)
def internal_server_error(error):
    if request.is_json or request.path.startswith("/chatbot/") or "/api/" in request.path:
        return jsonify({"success": False, "error": "An internal server error occurred. Please try again later."}), 500
    return render_template("base.html", error_title="500 - Server Error", error_message="An internal server error occurred. Please try again later."), 500


# ============================================================
# HOME PAGE
# ============================================================

@app.route("/")
def index():
    return render_template("landing.html")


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
        port=5000,
        debug=True
    )
