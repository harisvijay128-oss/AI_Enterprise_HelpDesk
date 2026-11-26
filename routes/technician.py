from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from services.ticket_service import (
    add_ticket_comment,
    claim_ticket,
    get_ticket,
    list_technician_tickets,
    list_unassigned_queue_tickets,
    technician_can_access,
    ticket_history,
    transition_ticket,
)
from database.database import get_db
from utils.decorators import role_required
from utils.security import sanitize_text

technician_bp = Blueprint("technician", __name__, url_prefix="/technician")

@technician_bp.route("/dashboard")
@role_required("TECHNICIAN")
def dashboard():
    user_id = session["user_id"]
    tickets = list_technician_tickets(user_id)
    active = [ticket for ticket in tickets if ticket["status"] not in {"CLOSED", "RESOLVED"}]

    # Fetch department from DB if missing in session
    dept = session.get("department")
    if not dept:
        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT department FROM users WHERE id = %s", (user_id,))
        row = cur.fetchone()
        cur.close()
        dept = row["department"] if row else None
        session["department"] = dept

    unassigned = list_unassigned_queue_tickets(dept)

    return render_template(
        "technician/dashboard.html",
        tickets=tickets[:5],
        active_count=len(active),
        unassigned_tickets=unassigned,
        department=dept or "General"
    )

@technician_bp.route("/tickets")
@role_required("TECHNICIAN")
def tickets():
    return render_template("tickets/list.html", tickets=list_technician_tickets(session["user_id"]), portal="technician")

@technician_bp.route("/tickets/<int:ticket_id>")
@role_required("TECHNICIAN")
def ticket_detail(ticket_id):
    if not technician_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or not accessible in your department.", "danger")
        return redirect(url_for("technician.tickets"))
    ticket = get_ticket(ticket_id)
    return render_template("tickets/detail.html", ticket=ticket, history=ticket_history(ticket_id), portal="technician")

@technician_bp.route("/tickets/<int:ticket_id>/claim", methods=["POST"])
@role_required("TECHNICIAN")
def claim(ticket_id):
    success, message = claim_ticket(ticket_id, session["user_id"])
    flash(message, "success" if success else "danger")
    return redirect(url_for("technician.ticket_detail", ticket_id=ticket_id))

@technician_bp.route("/tickets/<int:ticket_id>/transition", methods=["POST"])
@role_required("TECHNICIAN")
def transition(ticket_id):
    if not technician_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or not assigned to you.", "danger")
        return redirect(url_for("technician.tickets"))
    success, message = transition_ticket(ticket_id, session["user_id"], "TECHNICIAN", request.form.get("status", ""), request.form.get("comment", ""))
    flash(message, "success" if success else "danger")
    return redirect(url_for("technician.ticket_detail", ticket_id=ticket_id))

@technician_bp.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
@role_required("TECHNICIAN")
def add_comment(ticket_id):
    if not technician_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or not assigned to you.", "danger")
        return redirect(url_for("technician.tickets"))
    comment = sanitize_text(request.form.get("comment", ""), max_length=2000)
    success, message = add_ticket_comment(ticket_id, session["user_id"], comment)
    flash(message, "success" if success else "danger")
    return redirect(url_for("technician.ticket_detail", ticket_id=ticket_id))


