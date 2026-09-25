from flask import Blueprint, flash, redirect, render_template, request, session, url_for, jsonify
from services.ticket_service import add_ticket_comment, create_ticket, employee_can_access, get_ticket, list_employee_tickets, ticket_history, transition_ticket
from services.ml_service import predict_ticket
from utils.decorators import role_required

employee_bp = Blueprint("employee", __name__, url_prefix="/employee")

@employee_bp.route("/dashboard")
@role_required("EMPLOYEE")
def dashboard():
    tickets = list_employee_tickets(session["user_id"])
    return render_template("employee/dashboard.html", tickets=tickets[:5], total_tickets=len(tickets))

@employee_bp.route("/tickets")
@role_required("EMPLOYEE")
def tickets():
    return render_template("tickets/list.html", tickets=list_employee_tickets(session["user_id"]), portal="employee")

@employee_bp.route("/api/predict", methods=["POST"])
@role_required("EMPLOYEE")
def api_predict():
    data = request.get_json(silent=True) or request.form
    subject = data.get("subject", "").strip()
    description = data.get("description", "").strip()
    if not subject and not description:
        return jsonify({"success": False, "error": "Subject or description required"}), 400
    pred = predict_ticket(subject, description)
    return jsonify({
        "success": True,
        "queue": pred["queue"],
        "queue_confidence": pred["queue_confidence"],
        "priority": pred["priority"],
        "priority_confidence": pred["priority_confidence"]
    })

@employee_bp.route("/tickets/create", methods=["GET", "POST"])
@role_required("EMPLOYEE")
def create():
    if request.method == "GET":
        return render_template("employee/create_ticket.html")
    subject, description = request.form.get("subject", "").strip(), request.form.get("description", "").strip()
    queue, priority = request.form.get("queue", "").strip(), request.form.get("priority", "MEDIUM").upper()
    if not subject or not description:
        flash("Subject and description are required.", "danger")
        return render_template("employee/create_ticket.html")
    ticket_id = create_ticket(
        employee_id=session["user_id"],
        subject=subject,
        description=description,
        queue=queue or None,
        priority=priority if priority in {"LOW", "MEDIUM", "HIGH", "CRITICAL"} else "MEDIUM"
    )
    flash("Your ticket was created successfully.", "success")
    return redirect(url_for("employee.ticket_detail", ticket_id=ticket_id))

@employee_bp.route("/tickets/<int:ticket_id>")
@role_required("EMPLOYEE")
def ticket_detail(ticket_id):
    if not employee_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or permission denied.", "danger")
        return redirect(url_for("employee.tickets"))
    ticket = get_ticket(ticket_id)
    return render_template("tickets/detail.html", ticket=ticket, history=ticket_history(ticket_id), portal="employee")

@employee_bp.route("/tickets/<int:ticket_id>/transition", methods=["POST"])
@role_required("EMPLOYEE")
def transition(ticket_id):
    if not employee_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or permission denied.", "danger")
        return redirect(url_for("employee.tickets"))
    success, message = transition_ticket(ticket_id, session["user_id"], "EMPLOYEE", request.form.get("status", ""), request.form.get("comment", ""))
    flash(message, "success" if success else "danger")
    return redirect(url_for("employee.ticket_detail", ticket_id=ticket_id))

@employee_bp.route("/tickets/<int:ticket_id>/comment", methods=["POST"])
@role_required("EMPLOYEE")
def add_comment(ticket_id):
    if not employee_can_access(ticket_id, session["user_id"]):
        flash("Ticket not found or permission denied.", "danger")
        return redirect(url_for("employee.tickets"))
    comment = request.form.get("comment", "")
    success, message = add_ticket_comment(ticket_id, session["user_id"], comment)
    flash(message, "success" if success else "danger")
    return redirect(url_for("employee.ticket_detail", ticket_id=ticket_id))

