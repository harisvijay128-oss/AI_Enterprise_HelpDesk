"""User Profile View, Profile Photo Upload, and Admin-Approved Detail Update Requests."""

import os
import uuid
from pathlib import Path
from flask import Blueprint, flash, redirect, render_template, request, session, url_for, current_app
from PIL import Image, ImageOps

from database.database import get_db
from services.notification_service import create_notification
from utils.decorators import login_required
from utils.security import sanitize_text, check_rate_limit

profile_bp = Blueprint("profile", __name__, url_prefix="/profile")

ALLOWED_AVATAR_EXTS = {"png", "jpg", "jpeg", "webp"}
MAX_AVATAR_BYTES = 2 * 1024 * 1024  # 2 MB


def _avatar_upload_dir():
    upload_dir = Path(current_app.root_path) / "static" / "uploads" / "avatars"
    upload_dir.mkdir(parents=True, exist_ok=True)
    return upload_dir


def _delete_old_avatar(relative_path):
    if not relative_path:
        return
    try:
        # Only delete files strictly inside static/uploads/avatars
        if not str(relative_path).startswith("uploads/avatars/"):
            return
        target = (Path(current_app.root_path) / "static" / relative_path).resolve()
        avatars_root = _avatar_upload_dir().resolve()
        if target.parent == avatars_root and target.exists():
            target.unlink()
    except Exception:
        pass


@profile_bp.route("", methods=["GET"])
@profile_bp.route("/", methods=["GET"])
@login_required
def view_profile():
    """Display the signed-in user's account details, profile photo, and update request history."""
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        """
        SELECT id, full_name, email, role, technician_type, organization,
               employee_id, department, phone, profile_photo, status,
               email_verified, created_at, last_login
        FROM users
        WHERE id = %s
        LIMIT 1
        """,
        (user_id,),
    )
    user = cursor.fetchone()

    cursor.execute(
        """
        SELECT r.*, reviewer.full_name AS reviewer_name
        FROM profile_update_requests r
        LEFT JOIN users reviewer ON reviewer.id = r.reviewed_by
        WHERE r.user_id = %s
        ORDER BY r.created_at DESC
        LIMIT 10
        """,
        (user_id,),
    )
    update_requests = cursor.fetchall()
    cursor.close()

    if not user:
        flash("User profile not found.", "danger")
        return redirect(url_for("index"))

    pending_request = next((r for r in update_requests if r["status"] == "PENDING"), None)

    return render_template(
        "profile/index.html",
        user=user,
        pending_request=pending_request,
        update_requests=update_requests,
    )


@profile_bp.route("/photo", methods=["POST"])
@login_required
def upload_photo():
    """Upload and safely process a profile photo for the signed-in user."""
    user_id = session["user_id"]
    allowed, wait_sec = check_rate_limit("avatar_upload", str(user_id), max_requests=10, window_seconds=60)
    if not allowed:
        flash(f"Too many upload attempts. Please wait {wait_sec}s.", "danger")
        return redirect(url_for("profile.view_profile"))

    file = request.files.get("profile_photo")
    if not file or not file.filename:
        flash("Please choose an image file to upload.", "danger")
        return redirect(url_for("profile.view_profile"))

    ext = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if ext not in ALLOWED_AVATAR_EXTS:
        flash("Unsupported image format. Please upload PNG, JPG, JPEG, or WEBP.", "danger")
        return redirect(url_for("profile.view_profile"))

    # Check raw size before decoding
    file.stream.seek(0, os.SEEK_END)
    size_bytes = file.stream.tell()
    file.stream.seek(0)
    if size_bytes > MAX_AVATAR_BYTES:
        flash("Profile photo must be 2 MB or smaller.", "danger")
        return redirect(url_for("profile.view_profile"))

    try:
        img = Image.open(file.stream)
        img.verify()
        file.stream.seek(0)
        img = Image.open(file.stream)
        img = ImageOps.exif_transpose(img)
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGB")
        elif ext in ("jpg", "jpeg") and img.mode == "RGBA":
            img = img.convert("RGB")

        img.thumbnail((400, 400))
        safe_name = f"avatar_{user_id}_{uuid.uuid4().hex[:12]}.{'jpg' if ext == 'jpeg' else ext}"
        save_path = _avatar_upload_dir() / safe_name
        save_fmt = "JPEG" if ext in ("jpg", "jpeg") else ext.upper()
        img.save(save_path, format=save_fmt, optimize=True)
    except Exception:
        flash("Invalid or corrupted image file. Please select a valid photo.", "danger")
        return redirect(url_for("profile.view_profile"))

    rel_path = f"uploads/avatars/{safe_name}"

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT profile_photo FROM users WHERE id = %s", (user_id,))
    old_row = cursor.fetchone()
    old_photo = old_row["profile_photo"] if old_row else None

    cursor.execute("UPDATE users SET profile_photo = %s WHERE id = %s", (rel_path, user_id))
    db.commit()
    cursor.close()

    _delete_old_avatar(old_photo)
    session["profile_photo"] = rel_path
    flash("Profile photo updated successfully!", "success")
    return redirect(url_for("profile.view_profile"))


@profile_bp.route("/photo/remove", methods=["POST"])
@login_required
def remove_photo():
    """Remove the user's custom profile photo."""
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT profile_photo FROM users WHERE id = %s", (user_id,))
    row = cursor.fetchone()
    old_photo = row["profile_photo"] if row else None

    cursor.execute("UPDATE users SET profile_photo = NULL WHERE id = %s", (user_id,))
    db.commit()
    cursor.close()

    _delete_old_avatar(old_photo)
    session.pop("profile_photo", None)
    flash("Profile photo removed.", "info")
    return redirect(url_for("profile.view_profile"))


@profile_bp.route("/request-update", methods=["POST"])
@login_required
def request_update():
    """Update profile directly for ADMIN; submit an Admin-approval request for EMPLOYEE/TECHNICIAN."""
    user_id = session["user_id"]
    user_role = session.get("role", "EMPLOYEE")
    allowed, wait_sec = check_rate_limit("profile_update_req", str(user_id), max_requests=6, window_seconds=60)
    if not allowed:
        flash(f"Please wait {wait_sec}s before submitting another update.", "danger")
        return redirect(url_for("profile.view_profile"))

    full_name = sanitize_text(request.form.get("full_name", ""), max_length=150)
    department = sanitize_text(request.form.get("department", ""), max_length=100)
    phone = sanitize_text(request.form.get("phone", ""), max_length=30)
    organization = sanitize_text(request.form.get("organization", ""), max_length=150)
    reason = sanitize_text(request.form.get("reason", ""), max_length=500)

    if not full_name:
        flash("Full Name cannot be empty.", "danger")
        return redirect(url_for("profile.view_profile"))

    db = get_db()
    cursor = db.cursor()

    # Admins update their own profile directly without needing approval
    if user_role == "ADMIN":
        cursor.execute(
            """
            UPDATE users
            SET full_name = %s,
                department = %s,
                phone = %s,
                organization = %s
            WHERE id = %s
            """,
            (
                full_name,
                department or None,
                phone or None,
                organization or None,
                user_id,
            ),
        )
        db.commit()
        cursor.close()
        session["full_name"] = full_name
        session["department"] = department or None
        flash("Your Administrator profile details have been updated immediately.", "success")
        return redirect(url_for("profile.view_profile"))

    # Supersede previous pending requests for this non-admin user
    cursor.execute(
        """
        UPDATE profile_update_requests
        SET status = 'REJECTED', admin_note = 'Superseded by newer request', reviewed_at = CURRENT_TIMESTAMP
        WHERE user_id = %s AND status = 'PENDING'
        """,
        (user_id,),
    )

    cursor.execute(
        """
        INSERT INTO profile_update_requests
            (user_id, requested_full_name, requested_department, requested_phone, requested_organization, reason, status)
        VALUES (%s, %s, %s, %s, %s, %s, 'PENDING')
        """,
        (
            user_id,
            full_name,
            department or None,
            phone or None,
            organization or None,
            reason or None,
        ),
    )

    # Notify all active Admins
    cursor.execute("SELECT id FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE'")
    admins = cursor.fetchall()
    db.commit()
    cursor.close()

    requester_name = session.get("full_name", "A user")
    for adm in admins:
        create_notification(
            adm["id"],
            "Profile Update Request",
            f"{requester_name} requested profile detail changes awaiting your approval.",
            "SYSTEM",
        )

    flash(
        "Your profile update request has been submitted! Changes will take effect after Administrator approval.",
        "info",
    )
    return redirect(url_for("profile.view_profile"))
