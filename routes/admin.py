from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from database.database import get_db
from utils.decorators import login_required, role_required
from utils.security import hash_password, validate_password_strength, sanitize_text
from services.ticket_service import (
    active_technicians,
    add_ticket_comment,
    assign_ticket,
    get_ticket,
    list_all_tickets,
    ticket_history,
    transition_ticket,
)
import json
import re
from services.assignment_service import auto_assign_ticket, suggest_technician_for_ticket
from services.rag_service import refresh_knowledge_base_cache
from services.notification_service import create_notification


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


# ============================================================
# ADMIN DASHBOARD
# ============================================================

@admin_bp.route("/dashboard")
@login_required
@role_required("ADMIN")
def dashboard():
    db = get_db()
    cursor = db.cursor()

    # Total employees
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'EMPLOYEE'
    """)
    total_employees = cursor.fetchone()["total"]

    # Pending employees
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'EMPLOYEE'
        AND status = 'PENDING'
    """)
    pending_employees = cursor.fetchone()["total"]

    # Active employees
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'EMPLOYEE'
        AND status = 'ACTIVE'
    """)
    active_employees = cursor.fetchone()["total"]

    # Total technicians
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'TECHNICIAN'
    """)
    total_technicians = cursor.fetchone()["total"]

    # Active technicians
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'TECHNICIAN'
        AND status = 'ACTIVE'
    """)
    active_technicians = cursor.fetchone()["total"]

    # Internal vs Third-Party Technicians
    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'TECHNICIAN'
        AND (technician_type = 'INTERNAL' OR technician_type IS NULL)
    """)
    internal_technicians = cursor.fetchone()["total"]

    cursor.execute("""
        SELECT COUNT(*) AS total
        FROM users
        WHERE role = 'TECHNICIAN'
        AND technician_type = 'THIRD_PARTY'
    """)
    third_party_technicians = cursor.fetchone()["total"]

    # Ticket statistics
    cursor.execute("SELECT COUNT(*) AS total FROM tickets")
    total_tickets = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM tickets WHERE status NOT IN ('RESOLVED', 'CLOSED')")
    active_tickets = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM tickets WHERE status IN ('RESOLVED', 'CLOSED')")
    resolved_tickets = cursor.fetchone()["total"]

    cursor.close()

    recent_tickets = list_all_tickets()[:5]

    return render_template(
        "admin/dashboard.html",
        total_employees=total_employees,
        pending_employees=pending_employees,
        active_employees=active_employees,
        total_technicians=total_technicians,
        active_technicians=active_technicians,
        internal_technicians=internal_technicians,
        third_party_technicians=third_party_technicians,
        total_tickets=total_tickets,
        active_tickets=active_tickets,
        resolved_tickets=resolved_tickets,
        recent_tickets=recent_tickets
    )


# ============================================================
# EMPLOYEE MANAGEMENT
# ============================================================

@admin_bp.route("/employees")
@login_required
@role_required("ADMIN")
def employees():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT
            id,
            full_name,
            email,
            employee_id,
            department,
            phone,
            status,
            email_verified,
            created_at
        FROM users
        WHERE role = 'EMPLOYEE'
        ORDER BY created_at DESC
    """)

    employees = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/employees.html",
        employees=employees
    )


# ============================================================
# APPROVE EMPLOYEE
# ============================================================

@admin_bp.route("/employees/<int:user_id>/approve", methods=["POST"])
@login_required
@role_required("ADMIN")
def approve_employee(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT id, full_name, status
        FROM users
        WHERE id = %s
        AND role = 'EMPLOYEE'
    """, (user_id,))

    employee = cursor.fetchone()

    if not employee:
        cursor.close()
        flash("Employee not found.", "danger")
        return redirect(url_for("admin.employees"))

    if employee["status"] == "ACTIVE":
        cursor.close()
        flash("Employee is already active.", "info")
        return redirect(url_for("admin.employees"))

    cursor.execute("""
        UPDATE users
        SET
            status = 'ACTIVE',
            email_verified = TRUE,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        AND role = 'EMPLOYEE'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash(
        f"Employee '{employee['full_name']}' approved successfully.",
        "success"
    )

    return redirect(url_for("admin.employees"))


# ============================================================
# REJECT EMPLOYEE
# ============================================================

@admin_bp.route("/employees/<int:user_id>/reject", methods=["POST"])
@login_required
@role_required("ADMIN")
def reject_employee(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE users
        SET
            status = 'REJECTED',
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        AND role = 'EMPLOYEE'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash("Employee rejected.", "warning")
    return redirect(url_for("admin.employees"))


# ============================================================
# SUSPEND EMPLOYEE
# ============================================================

@admin_bp.route("/employees/<int:user_id>/suspend", methods=["POST"])
@login_required
@role_required("ADMIN")
def suspend_employee(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE users
        SET
            status = 'SUSPENDED',
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        AND role = 'EMPLOYEE'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash("Employee suspended.", "warning")
    return redirect(url_for("admin.employees"))


# ============================================================
# ACTIVATE EMPLOYEE AGAIN
# ============================================================

@admin_bp.route("/employees/<int:user_id>/activate", methods=["POST"])
@login_required
@role_required("ADMIN")
def activate_employee(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE users
        SET
            status = 'ACTIVE',
            updated_at = CURRENT_TIMESTAMP
        WHERE id = %s
        AND role = 'EMPLOYEE'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash("Employee activated successfully.", "success")
    return redirect(url_for("admin.employees"))


# ============================================================
# TECHNICIAN MANAGEMENT
# ============================================================

@admin_bp.route("/technicians")
@login_required
@role_required("ADMIN")
def technicians():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT
            id,
            full_name,
            email,
            employee_id,
            department,
            technician_type,
            organization,
            phone,
            status,
            created_at
        FROM users
        WHERE role = 'TECHNICIAN'
        ORDER BY created_at DESC
    """)

    technicians = cursor.fetchall()
    cursor.close()

    return render_template(
        "admin/technicians.html",
        technicians=technicians
    )


# ============================================================
# CREATE TECHNICIAN
# ============================================================

@admin_bp.route("/technicians/create", methods=["GET", "POST"])
@login_required
@role_required("ADMIN")
def create_technician():
    if request.method == "GET":
        return render_template("admin/create_technician.html")

    full_name = sanitize_text(request.form.get("full_name", ""), max_length=120)
    email = sanitize_text(request.form.get("email", ""), max_length=150).lower()
    password = request.form.get("password", "")
    employee_id = sanitize_text(request.form.get("employee_id", ""), max_length=50)
    department = sanitize_text(request.form.get("department", ""), max_length=100)
    phone = sanitize_text(request.form.get("phone", ""), max_length=30)
    technician_type = sanitize_text(request.form.get("technician_type", "INTERNAL"), max_length=20)
    if technician_type not in ("INTERNAL", "THIRD_PARTY"):
        technician_type = "INTERNAL"

    custom_org = sanitize_text(request.form.get("organization", ""), max_length=120)
    organization = custom_org if custom_org else ("Phoenix Softech" if technician_type == "INTERNAL" else "Third-Party Service Provider")

    if not full_name:
        flash("Full name is required.", "danger")
        return redirect(url_for("admin.create_technician"))

    if not email or "@" not in email:
        flash("Valid email is required.", "danger")
        return redirect(url_for("admin.create_technician"))

    valid_pass, pass_msg = validate_password_strength(password)
    if not valid_pass:
        flash(pass_msg, "danger")
        return redirect(url_for("admin.create_technician"))

    db = get_db()
    cursor = db.cursor()

    # Check duplicate email
    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        cursor.close()
        flash("An account with this email already exists.", "danger")
        return redirect(url_for("admin.create_technician"))

    # Check duplicate employee ID
    if employee_id:
        cursor.execute("SELECT id FROM users WHERE employee_id = %s", (employee_id,))
        if cursor.fetchone():
            cursor.close()
            flash("This employee ID is already in use.", "danger")
            return redirect(url_for("admin.create_technician"))

    password_hash = hash_password(password)

    cursor.execute("""
        INSERT INTO users
        (full_name, email, password_hash, role, technician_type, organization, employee_id, department, phone, status, email_verified)
        VALUES (%s, %s, %s, 'TECHNICIAN', %s, %s, %s, %s, %s, 'ACTIVE', TRUE)
    """, (
        full_name,
        email,
        password_hash,
        technician_type,
        organization,
        employee_id if employee_id else None,
        department if department else None,
        phone if phone else None
    ))

    db.commit()
    cursor.close()

    flash(f"Technician '{full_name}' ({technician_type.replace('_', ' ').title()}) created successfully.", "success")
    return redirect(url_for("admin.technicians"))


# ============================================================
# SUSPEND TECHNICIAN
# ============================================================

@admin_bp.route("/technicians/<int:user_id>/suspend", methods=["POST"])
@login_required
@role_required("ADMIN")
def suspend_technician(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE users
        SET status = 'SUSPENDED', updated_at = CURRENT_TIMESTAMP
        WHERE id = %s AND role = 'TECHNICIAN'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash("Technician suspended.", "warning")
    return redirect(url_for("admin.technicians"))


# ============================================================
# ACTIVATE TECHNICIAN
# ============================================================

@admin_bp.route("/technicians/<int:user_id>/activate", methods=["POST"])
@login_required
@role_required("ADMIN")
def activate_technician(user_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        UPDATE users
        SET status = 'ACTIVE', updated_at = CURRENT_TIMESTAMP
        WHERE id = %s AND role = 'TECHNICIAN'
    """, (user_id,))

    db.commit()
    cursor.close()

    flash("Technician activated successfully.", "success")
    return redirect(url_for("admin.technicians"))


# ============================================================
# TICKET MONITORING AND ASSIGNMENT
# ============================================================

@admin_bp.route("/tickets")
@login_required
@role_required("ADMIN")
def tickets():
    return render_template("tickets/list.html", tickets=list_all_tickets(), portal="admin")


@admin_bp.route("/tickets/<int:ticket_id>")
@login_required
@role_required("ADMIN")
def ticket_detail(ticket_id):
    ticket = get_ticket(ticket_id)
    if not ticket:
        flash("Ticket not found.", "danger")
        return redirect(url_for("admin.tickets"))
    suggestion = suggest_technician_for_ticket(ticket_id)
    return render_template(
        "tickets/detail.html",
        ticket=ticket,
        history=ticket_history(ticket_id),
        technicians=active_technicians(),
        suggestion=suggestion,
        portal="admin"
    )


@admin_bp.route("/tickets/<int:ticket_id>/assign", methods=["POST"])
@login_required
@role_required("ADMIN")
def assign(ticket_id):
    try:
        technician_id = int(request.form.get("technician_id", ""))
    except ValueError:
        flash("Choose a technician.", "danger")
        return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))
    success, message = assign_ticket(ticket_id, technician_id, session["user_id"])
    flash(message, "success" if success else "danger")
    return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))


@admin_bp.route("/tickets/<int:ticket_id>/auto-assign", methods=["POST"])
@login_required
@role_required("ADMIN")
def auto_assign(ticket_id):
    success, message = auto_assign_ticket(ticket_id, session["user_id"])
    flash(message, "success" if success else "danger")
    return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))


@admin_bp.route("/tickets/<int:ticket_id>/transition", methods=["POST"])
@login_required
@role_required("ADMIN")
def transition(ticket_id):
    status = request.form.get("status", "").strip().upper()
    comment = request.form.get("comment", "").strip()
    if not status:
        flash("Please select a status to apply.", "danger")
        return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))
    success, message = transition_ticket(ticket_id, session["user_id"], "ADMIN", status, comment)
    flash(message, "success" if success else "danger")
    return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))


@admin_bp.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
@login_required
@role_required("ADMIN")
def add_comment(ticket_id):
    comment = sanitize_text(request.form.get("comment", ""), max_length=2000)
    success, message = add_ticket_comment(ticket_id, session["user_id"], comment)
    flash(message, "success" if success else "danger")
    return redirect(url_for("admin.ticket_detail", ticket_id=ticket_id))


# ============================================================
# KNOWLEDGE BASE MANAGEMENT (PHASE 3 RAG)
# ============================================================

@admin_bp.route("/knowledge-base")
@login_required
@role_required("ADMIN")
def knowledge_base():
    """Admin dashboard to view, filter, and manage enterprise RAG knowledge articles."""
    search_query = request.args.get("q", "").strip()
    category_filter = request.args.get("category", "").strip()

    db = get_db()
    cursor = db.cursor()

    # Query metrics
    cursor.execute("SELECT COUNT(*) AS total FROM knowledge_base")
    total_articles = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM knowledge_base WHERE is_active = TRUE")
    active_articles = cursor.fetchone()["total"]

    cursor.execute("SELECT COALESCE(SUM(views_count), 0) AS total FROM knowledge_base")
    total_views = cursor.fetchone()["total"]

    cursor.execute("SELECT COALESCE(SUM(helpful_count), 0) AS total FROM knowledge_base")
    total_helpful = cursor.fetchone()["total"]

    cursor.execute("SELECT DISTINCT category FROM knowledge_base ORDER BY category ASC")
    categories = [row["category"] for row in cursor.fetchall()]

    # Query filtered articles
    sql = "SELECT * FROM knowledge_base WHERE 1=1"
    params = []

    if category_filter:
        sql += " AND category = %s"
        params.append(category_filter)

    if search_query:
        sql += " AND (title LIKE %s OR keywords LIKE %s OR symptoms LIKE %s OR kb_code LIKE %s)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term, like_term])

    sql += " ORDER BY id DESC"
    cursor.execute(sql, tuple(params))
    articles = cursor.fetchall()

    # Parse resolution_steps JSON for template rendering
    for art in articles:
        steps = art.get("resolution_steps")
        if isinstance(steps, str):
            try:
                art["steps_list"] = json.loads(steps)
            except Exception:
                art["steps_list"] = [steps]
        elif isinstance(steps, list):
            art["steps_list"] = steps
        else:
            art["steps_list"] = []

    cursor.close()

    return render_template(
        "admin/knowledge_base.html",
        articles=articles,
        categories=categories,
        search_query=search_query,
        category_filter=category_filter,
        metrics={
            "total": total_articles,
            "active": active_articles,
            "views": total_views,
            "helpful": total_helpful
        }
    )


@admin_bp.route("/knowledge-base/create", methods=["POST"])
@login_required
@role_required("ADMIN")
def create_knowledge_article():
    """Create a new knowledge base article and refresh the vector index."""
    title = sanitize_text(request.form.get("title", ""), max_length=200)
    category = sanitize_text(request.form.get("category", ""), max_length=100)
    keywords = sanitize_text(request.form.get("keywords", ""), max_length=500)
    symptoms = sanitize_text(request.form.get("symptoms", ""), max_length=500)
    steps_raw = sanitize_text(request.form.get("resolution_steps", ""), max_length=4000)
    kb_code = sanitize_text(request.form.get("kb_code", ""), max_length=40)

    if not title or not category or not steps_raw:
        flash("Title, Category, and Resolution Steps are required.", "danger")
        return redirect(url_for("admin.knowledge_base"))

    # Parse resolution steps (newline separated)
    steps = [line.strip() for line in steps_raw.split("\n") if line.strip()]
    if not steps:
        flash("Please provide at least one resolution step.", "danger")
        return redirect(url_for("admin.knowledge_base"))

    db = get_db()
    cursor = db.cursor()

    if not kb_code:
        prefix = re.sub(r'[^A-Z]', '', category.upper())[:3] or "GEN"
        cursor.execute("SELECT COUNT(*) AS total FROM knowledge_base")
        cnt = cursor.fetchone()["total"] + 1
        kb_code = f"KB-{prefix}-{cnt:03d}"

    try:
        cursor.execute("""
            INSERT INTO knowledge_base (kb_code, title, category, keywords, symptoms, resolution_steps, is_active)
            VALUES (%s, %s, %s, %s, %s, %s, TRUE)
        """, (kb_code, title, category, keywords, symptoms, json.dumps(steps)))
        db.commit()
        cursor.close()

        refresh_knowledge_base_cache()
        flash(f"Knowledge article '{title}' ({kb_code}) created successfully!", "success")
    except Exception as e:
        db.rollback()
        cursor.close()
        flash(f"Failed to create article: {e}", "danger")

    return redirect(url_for("admin.knowledge_base"))


@admin_bp.route("/knowledge-base/<int:article_id>/edit", methods=["POST"])
@login_required
@role_required("ADMIN")
def edit_knowledge_article(article_id):
    """Update an existing knowledge base article."""
    title = sanitize_text(request.form.get("title", ""), max_length=200)
    category = sanitize_text(request.form.get("category", ""), max_length=100)
    keywords = sanitize_text(request.form.get("keywords", ""), max_length=500)
    symptoms = sanitize_text(request.form.get("symptoms", ""), max_length=500)
    steps_raw = sanitize_text(request.form.get("resolution_steps", ""), max_length=4000)

    if not title or not category or not steps_raw:
        flash("Title, Category, and Resolution Steps are required.", "danger")
        return redirect(url_for("admin.knowledge_base"))

    steps = [line.strip() for line in steps_raw.split("\n") if line.strip()]

    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("""
            UPDATE knowledge_base
            SET title = %s, category = %s, keywords = %s, symptoms = %s, resolution_steps = %s
            WHERE id = %s
        """, (title, category, keywords, symptoms, json.dumps(steps), article_id))
        db.commit()
        cursor.close()

        refresh_knowledge_base_cache()
        flash("Knowledge article updated successfully!", "success")
    except Exception as e:
        db.rollback()
        cursor.close()
        flash(f"Failed to update article: {e}", "danger")

    return redirect(url_for("admin.knowledge_base"))


@admin_bp.route("/knowledge-base/<int:article_id>/toggle", methods=["POST"])
@login_required
@role_required("ADMIN")
def toggle_knowledge_article(article_id):
    """Toggle article active/inactive status."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("UPDATE knowledge_base SET is_active = NOT is_active WHERE id = %s", (article_id,))
        db.commit()
        cursor.close()

        refresh_knowledge_base_cache()
        flash("Knowledge article status updated.", "info")
    except Exception as e:
        db.rollback()
        cursor.close()
        flash(f"Error toggling status: {e}", "danger")

    return redirect(url_for("admin.knowledge_base"))


@admin_bp.route("/knowledge-base/<int:article_id>/delete", methods=["POST"])
@login_required
@role_required("ADMIN")
def delete_knowledge_article(article_id):
    """Delete article from knowledge base."""
    db = get_db()
    cursor = db.cursor()
    try:
        cursor.execute("DELETE FROM knowledge_base WHERE id = %s", (article_id,))
        db.commit()
        cursor.close()

        refresh_knowledge_base_cache()
        flash("Knowledge article deleted successfully.", "warning")
    except Exception as e:
        db.rollback()
        cursor.close()
        flash(f"Error deleting article: {e}", "danger")

    return redirect(url_for("admin.knowledge_base"))


# ============================================================
# PROFILE UPDATE REQUESTS (ADMIN APPROVAL WORKFLOW)
# ============================================================

@admin_bp.route("/profile-requests")
@admin_bp.route("/profile-requests/")
@login_required
@role_required("ADMIN")
def profile_requests():
    """List pending and reviewed user profile update requests for Admin approval."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """
        SELECT r.*,
               u.full_name AS current_full_name,
               u.email AS user_email,
               u.role AS user_role,
               u.department AS current_department,
               u.phone AS current_phone,
               u.organization AS current_organization,
               u.profile_photo,
               adm.full_name AS reviewer_name
        FROM profile_update_requests r
        JOIN users u ON u.id = r.user_id
        LEFT JOIN users adm ON adm.id = r.reviewed_by
        ORDER BY FIELD(r.status, 'PENDING', 'APPROVED', 'REJECTED'), r.created_at DESC
        LIMIT 100
        """
    )
    requests_list = cursor.fetchall()
    cursor.close()

    pending_count = sum(1 for item in requests_list if item["status"] == "PENDING")
    return render_template(
        "admin/profile_requests.html",
        profile_requests=requests_list,
        pending_count=pending_count,
    )


@admin_bp.route("/profile-requests/<int:req_id>/approve", methods=["POST"])
@login_required
@role_required("ADMIN")
def approve_profile_request(req_id):
    """Approve a user's profile update request and apply changes to users table."""
    admin_note = sanitize_text(request.form.get("admin_note", ""), max_length=500)
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM profile_update_requests WHERE id = %s LIMIT 1",
        (req_id,),
    )
    req_row = cursor.fetchone()

    if not req_row or req_row["status"] != "PENDING":
        cursor.close()
        flash("Profile update request not found or already reviewed.", "warning")
        return redirect(url_for("admin.profile_requests"))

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
            req_row["requested_full_name"],
            req_row["requested_department"],
            req_row["requested_phone"],
            req_row["requested_organization"],
            req_row["user_id"],
        ),
    )

    cursor.execute(
        """
        UPDATE profile_update_requests
        SET status = 'APPROVED',
            admin_note = %s,
            reviewed_by = %s,
            reviewed_at = CURRENT_TIMESTAMP
        WHERE id = %s
        """,
        (admin_note or "Approved by administrator", session["user_id"], req_id),
    )
    db.commit()
    cursor.close()

    create_notification(
        req_row["user_id"],
        "Profile Update Approved",
        "Your requested profile detail changes have been approved and updated.",
        "SYSTEM",
    )
    flash("Profile update request approved and user details updated.", "success")
    return redirect(url_for("admin.profile_requests"))


@admin_bp.route("/profile-requests/<int:req_id>/reject", methods=["POST"])
@login_required
@role_required("ADMIN")
def reject_profile_request(req_id):
    """Reject a user's profile update request without altering user details."""
    admin_note = sanitize_text(request.form.get("admin_note", ""), max_length=500)
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM profile_update_requests WHERE id = %s LIMIT 1",
        (req_id,),
    )
    req_row = cursor.fetchone()

    if not req_row or req_row["status"] != "PENDING":
        cursor.close()
        flash("Profile update request not found or already reviewed.", "warning")
        return redirect(url_for("admin.profile_requests"))

    cursor.execute(
        """
        UPDATE profile_update_requests
        SET status = 'REJECTED',
            admin_note = %s,
            reviewed_by = %s,
            reviewed_at = CURRENT_TIMESTAMP
        WHERE id = %s
        """,
        (admin_note or "Declined by administrator", session["user_id"], req_id),
    )
    db.commit()
    cursor.close()

    create_notification(
        req_row["user_id"],
        "Profile Update Declined",
        f"Your profile update request was declined. {admin_note}".strip(),
        "SYSTEM",
    )
    flash("Profile update request declined.", "info")
    return redirect(url_for("admin.profile_requests"))
