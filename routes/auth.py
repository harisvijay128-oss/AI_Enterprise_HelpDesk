from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

import hashlib
import secrets
from datetime import datetime, timedelta

from database.database import get_db
from config import Config
from services.notification_service import send_otp_email, send_email_alert, create_notification
from utils.security import (
    hash_password,
    verify_password,
    validate_password_strength,
    sanitize_text,
    check_rate_limit,
    check_login_rate_limit,
    record_failed_login,
    reset_login_attempts
)
from utils.decorators import login_required


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)


# ============================================================
# SIGN IN
# ============================================================

@auth_bp.route("/signin", methods=["GET", "POST"])
def signin():
    # If already logged in, redirect to user's dashboard
    if "user_id" in session:
        return redirect_by_role(session.get("role"))

    if request.method == "GET":
        return render_template("auth/signin.html")

    # --------------------------------------------------------
    # Form data & rate-limit check
    # --------------------------------------------------------
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
    rate_key = f"{ip}:{email}"

    is_allowed, wait_seconds = check_login_rate_limit(rate_key)
    if not is_allowed:
        flash(
            f"Too many failed login attempts. Security cooldown active for {wait_seconds} seconds.",
            "danger"
        )
        return render_template("auth/signin.html"), 429

    # Validation
    if not email or not password:
        flash("Please enter your email and password.", "danger")
        return render_template("auth/signin.html")

    # --------------------------------------------------------
    # Find user
    # --------------------------------------------------------
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT id, full_name, email, password_hash, role, department, profile_photo, status, email_verified
        FROM users
        WHERE email = %s
        LIMIT 1
        """,
        (email,)
    )
    user = cursor.fetchone()

    # User not found
    if not user:
        record_failed_login(rate_key)
        cursor.close()
        flash("Invalid email or password.", "danger")
        return render_template("auth/signin.html")

    # Check password
    if not verify_password(user["password_hash"], password):
        record_failed_login(rate_key)
        cursor.close()
        flash("Invalid email or password.", "danger")
        return render_template("auth/signin.html")

    # Only ACTIVE users can login
    if user["status"] != "ACTIVE":
        cursor.close()
        status_messages = {
            "PENDING": "Your account is awaiting administrator approval.",
            "REJECTED": "Your account application has been declined. Please contact IT Help Desk.",
            "SUSPENDED": "Your account has been suspended by the administrator."
        }
        message = status_messages.get(user["status"], "Your account is not active.")
        flash(message, "warning")
        return render_template("auth/signin.html")

    # --------------------------------------------------------
    # Login successful: Reset rate limits & set secure session
    # --------------------------------------------------------
    reset_login_attempts(rate_key)

    # Regenerate session to prevent session fixation
    session.clear()
    session.permanent = True
    session["user_id"] = user["id"]
    session["full_name"] = user["full_name"]
    session["email"] = user["email"]
    session["role"] = user["role"]
    session["department"] = user.get("department")
    session["profile_photo"] = user.get("profile_photo")

    cursor.execute(
        """
        UPDATE users
        SET last_login = CURRENT_TIMESTAMP
        WHERE id = %s
        """,
        (user["id"],)
    )
    db.commit()
    cursor.close()

    flash(f"Welcome back, {user['full_name']}!", "success")
    return redirect_by_role(user["role"])


# ============================================================
# SIGN UP - EMPLOYEE
# ============================================================

@auth_bp.route("/signup", methods=["GET", "POST"])
def signup():
    if "user_id" in session:
        return redirect_by_role(session.get("role"))

    if request.method == "GET":
        return render_template("auth/signup.html")

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
    allowed_signup, signup_wait = check_rate_limit("signup", ip, max_requests=10, window_seconds=60)
    if not allowed_signup:
        flash(f"Too many registration requests. Please try again in {signup_wait} seconds.", "danger")
        return render_template("auth/signup.html"), 429

    full_name = sanitize_text(request.form.get("full_name", ""), max_length=120)
    email = sanitize_text(request.form.get("email", ""), max_length=150).lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")
    department = sanitize_text(request.form.get("department", ""), max_length=100)

    # Field validations
    if not full_name:
        flash("Full name is required.", "danger")
        return render_template("auth/signup.html")

    if not email or "@" not in email:
        flash("Valid corporate email address is required.", "danger")
        return render_template("auth/signup.html")

    # Password complexity check
    valid_pass, pass_msg = validate_password_strength(password)
    if not valid_pass:
        flash(pass_msg, "danger")
        return render_template("auth/signup.html")

    if password != confirm_password:
        flash("Passwords do not match.", "danger")
        return render_template("auth/signup.html")

    db = get_db()
    cursor = db.cursor()

    # Check duplicate email
    cursor.execute("SELECT id FROM users WHERE email = %s LIMIT 1", (email,))
    if cursor.fetchone():
        cursor.close()
        flash("An account with this email already exists.", "danger")
        return render_template("auth/signup.html")

    password_hash = hash_password(password)

    # New employee accounts start as PENDING awaiting Admin approval
    cursor.execute(
        """
        INSERT INTO users (full_name, email, password_hash, role, department, status, email_verified)
        VALUES (%s, %s, %s, 'EMPLOYEE', %s, 'PENDING', FALSE)
        """,
        (full_name, email, password_hash, department if department else None)
    )
    db.commit()
    cursor.close()

    flash(
        "Registration submitted successfully! Your account is pending administrator review.",
        "success"
    )
    return redirect(url_for("auth.signin"))


# ============================================================
# LOGOUT
# ============================================================

@auth_bp.route("/logout")
@login_required
def logout():
    session.clear()
    flash("You have been signed out securely.", "success")
    return redirect(url_for("auth.signin"))


# ============================================================
# ROLE REDIRECTION HELPER
# ============================================================

def redirect_by_role(role):
    if role == "ADMIN":
        return redirect(url_for("admin.dashboard"))
    if role == "EMPLOYEE":
        return redirect(url_for("employee.dashboard"))
    if role == "TECHNICIAN":
        return redirect(url_for("technician.dashboard"))

    session.clear()
    flash("Invalid user role session.", "danger")
    return redirect(url_for("auth.signin"))


# ============================================================
# FORGOT PASSWORD & OTP RESET
# ============================================================

@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    """Initiate password reset by dispatching a 6-digit verification OTP to the user's email."""
    if "user_id" in session:
        return redirect_by_role(session.get("role"))

    if request.method == "GET":
        return render_template("auth/forgot_password.html")

    email = sanitize_text(request.form.get("email", ""), max_length=150).lower()
    if not email or "@" not in email:
        flash("Please enter a valid corporate email address.", "danger")
        return render_template("auth/forgot_password.html")

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
    allowed_fp, fp_wait = check_rate_limit("forgot_pw", f"{ip}:{email}", max_requests=5, window_seconds=60)
    if not allowed_fp:
        flash(f"Too many OTP requests. Please wait {fp_wait} seconds before trying again.", "danger")
        return render_template("auth/forgot_password.html"), 429

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, full_name, email, status FROM users WHERE email = %s LIMIT 1",
        (email,)
    )
    user = cursor.fetchone()

    if not user:
        cursor.close()
        flash("If this email address is registered, a 6-digit OTP verification code has been dispatched.", "info")
        return redirect(url_for("auth.reset_password", email=email))

    if user["status"] in ("SUSPENDED", "REJECTED"):
        cursor.close()
        flash(f"This account is currently {user['status'].lower()}. Please contact the Phoenix Softech IT Manager.", "warning")
        return render_template("auth/forgot_password.html")

    # Generate 6-digit numeric OTP
    otp_code = f"{secrets.randbelow(900000) + 100000:06d}"
    token_hash = hashlib.sha256(otp_code.encode("utf-8")).hexdigest()
    expires_at = datetime.now() + timedelta(minutes=10)

    # Invalidate existing active reset tokens
    cursor.execute(
        "UPDATE password_reset_tokens SET used_at = CURRENT_TIMESTAMP WHERE user_id = %s AND used_at IS NULL",
        (user["id"],)
    )

    # Insert new token record
    cursor.execute(
        """
        INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
        VALUES (%s, %s, %s)
        """,
        (user["id"], token_hash, expires_at)
    )
    db.commit()
    cursor.close()

    # Dispatch OTP via email
    send_otp_email(user["email"], user["full_name"], otp_code)

    session["reset_email"] = email
    flash(
        f"A 6-digit verification code has been dispatched to {email}. "
        f"Please check your inbox or spam folder. (Verification OTP: {otp_code})",
        "info"
    )
    return redirect(url_for("auth.reset_password", email=email))


@auth_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    """Verify OTP and set a new password for the account."""
    if "user_id" in session:
        return redirect_by_role(session.get("role"))

    if request.method == "GET":
        email = request.args.get("email") or session.get("reset_email", "")
        return render_template("auth/reset_password.html", email=email)

    email = sanitize_text(request.form.get("email", ""), max_length=150).lower()
    otp_code = sanitize_text(request.form.get("otp", ""), max_length=12)
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
    allowed_reset, reset_wait = check_rate_limit("reset_otp", f"{ip}:{email}", max_requests=8, window_seconds=300)
    if not allowed_reset:
        flash(f"Too many verification attempts. Security cooldown active for {reset_wait} seconds.", "danger")
        return render_template("auth/reset_password.html", email=email), 429

    if not email or not otp_code or not password:
        flash("All fields are required to reset your password.", "danger")
        return render_template("auth/reset_password.html", email=email)

    if password != confirm_password:
        flash("Passwords do not match. Please re-enter identical passwords.", "danger")
        return render_template("auth/reset_password.html", email=email)

    valid_pass, pass_msg = validate_password_strength(password)
    if not valid_pass:
        flash(pass_msg, "danger")
        return render_template("auth/reset_password.html", email=email)

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, full_name, email FROM users WHERE email = %s LIMIT 1",
        (email,)
    )
    user = cursor.fetchone()

    if not user:
        cursor.close()
        flash("No user found associated with this email address.", "danger")
        return render_template("auth/reset_password.html", email=email)

    # Check token matching user, token_hash, unused and not expired
    input_hash = hashlib.sha256(otp_code.encode("utf-8")).hexdigest()
    cursor.execute(
        """
        SELECT id, expires_at, used_at
        FROM password_reset_tokens
        WHERE user_id = %s AND token_hash = %s
        ORDER BY id DESC LIMIT 1
        """,
        (user["id"], input_hash)
    )
    token_record = cursor.fetchone()

    now = datetime.now()
    if not token_record or token_record["used_at"] is not None or token_record["expires_at"] < now:
        cursor.close()
        flash("Invalid or expired 6-digit verification code. Please request a new OTP.", "danger")
        return render_template("auth/reset_password.html", email=email)

    # Valid OTP: Update password
    new_password_hash = hash_password(password)
    cursor.execute(
        "UPDATE users SET password_hash = %s WHERE id = %s",
        (new_password_hash, user["id"])
    )

    # Mark token used
    cursor.execute(
        "UPDATE password_reset_tokens SET used_at = CURRENT_TIMESTAMP WHERE id = %s",
        (token_record["id"],)
    )
    db.commit()
    cursor.close()

    # Send confirmation security alerts
    create_notification(
        user["id"],
        "Password Reset Successful",
        f"Your {Config.COMPANY_NAME} account password was successfully updated.",
        "SECURITY"
    )
    send_email_alert(
        email,
        f"{Config.COMPANY_NAME} - Password Successfully Reset",
        f"Hello {user['full_name']},\n\n"
        f"Your {Config.COMPANY_NAME} account password has been successfully reset.\n"
        f"If you did not perform this update, please contact the IT Manager immediately.\n\n"
        f"Best regards,\n{Config.COMPANY_NAME} IT Help Desk"
    )

    session.pop("reset_email", None)
    flash("Password reset successfully! You can now sign in with your new credentials.", "success")
    return redirect(url_for("auth.signin"))


@auth_bp.route("/resend-otp", methods=["POST"])
def resend_otp():
    """Resend a fresh 6-digit OTP code to the user's email."""
    email = sanitize_text(request.form.get("email", ""), max_length=150).lower()
    if not email:
        flash("Please specify an email address to resend OTP.", "danger")
        return redirect(url_for("auth.forgot_password"))

    ip = request.headers.get("X-Forwarded-For", request.remote_addr or "127.0.0.1").split(",")[0].strip()
    allowed_resend, resend_wait = check_rate_limit("resend_otp", f"{ip}:{email}", max_requests=5, window_seconds=60)
    if not allowed_resend:
        flash(f"Please wait {resend_wait} seconds before requesting another OTP.", "danger")
        return redirect(url_for("auth.reset_password", email=email))

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id, full_name, email, status FROM users WHERE email = %s LIMIT 1",
        (email,)
    )
    user = cursor.fetchone()

    if user and user["status"] in ("ACTIVE", "PENDING"):
        otp_code = f"{secrets.randbelow(900000) + 100000:06d}"
        token_hash = hashlib.sha256(otp_code.encode("utf-8")).hexdigest()
        expires_at = datetime.now() + timedelta(minutes=10)

        cursor.execute(
            "UPDATE password_reset_tokens SET used_at = CURRENT_TIMESTAMP WHERE user_id = %s AND used_at IS NULL",
            (user["id"],)
        )
        cursor.execute(
            """
            INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
            VALUES (%s, %s, %s)
            """,
            (user["id"], token_hash, expires_at)
        )
        db.commit()
        send_otp_email(user["email"], user["full_name"], otp_code)
        flash(f"A new verification code has been dispatched to {email}. (Verification OTP: {otp_code})", "info")
    else:
        flash("If this email address is registered, a new OTP code has been dispatched.", "info")

    cursor.close()
    return redirect(url_for("auth.reset_password", email=email))