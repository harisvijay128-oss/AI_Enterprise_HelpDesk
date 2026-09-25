"""Notifications route for user activity and ticket update alerts."""

from flask import Blueprint, render_template, request, session, jsonify, redirect, url_for
from database.database import get_db
from utils.decorators import login_required

notifications_bp = Blueprint("notifications", __name__, url_prefix="/notifications")


@notifications_bp.route("")
@notifications_bp.route("/")
@login_required
def list_notifications():
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """SELECT * FROM notifications
           WHERE user_id = %s
           ORDER BY created_at DESC LIMIT 50""",
        (user_id,),
    )
    items = cursor.fetchall()

    # Mark as read upon viewing the list
    cursor.execute(
        "UPDATE notifications SET is_read = TRUE WHERE user_id = %s",
        (user_id,),
    )
    db.commit()
    cursor.close()

    return render_template("notifications/list.html", notifications=items)


@notifications_bp.route("/unread-count")
@login_required
def unread_count():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"unread_count": 0})
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT COUNT(*) AS count FROM notifications WHERE user_id = %s AND is_read = FALSE",
        (user_id,),
    )
    row = cursor.fetchone()
    cursor.close()
    return jsonify({"unread_count": row["count"] if row else 0})
