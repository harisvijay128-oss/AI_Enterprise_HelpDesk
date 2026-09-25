"""Ticket business rules, persistence, history, and notifications."""

from database.database import get_db
from utils.helpers import generate_ticket_number
from services.ml_service import predict_ticket, record_ticket_prediction


STATUS_TRANSITIONS = {
    "PENDING": {"ACCEPTED", "REJECTED"},
    "ACCEPTED": {"IN_PROGRESS"},
    "IN_PROGRESS": {"RESOLVED", "FAILED"},
    "RESOLVED": {"CLOSED", "REOPENED"},
    "FAILED": {"REOPENED"},
    "REOPENED": {"ACCEPTED", "REJECTED"},
    "REJECTED": {"PENDING"},
}


def _notify(cursor, user_id, title, message, notification_type="TICKET"):
    cursor.execute(
        """INSERT INTO notifications (user_id, title, message, notification_type)
           VALUES (%s, %s, %s, %s)""",
        (user_id, title, message, notification_type),
    )


def _ticket_query(where_clause="", params=()):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        f"""SELECT t.*, e.full_name AS employee_name, e.email AS employee_email,
                    tech.full_name AS technician_name, tech.email AS technician_email
             FROM tickets t
             JOIN users e ON e.id = t.employee_id
             LEFT JOIN users tech ON tech.id = t.assigned_technician_id
             {where_clause}
             ORDER BY t.updated_at DESC""",
        params,
    )
    rows = cursor.fetchall()
    cursor.close()
    return rows


def get_ticket(ticket_id):
    tickets = _ticket_query("WHERE t.id = %s", (ticket_id,))
    return tickets[0] if tickets else None


def list_employee_tickets(employee_id):
    return _ticket_query("WHERE t.employee_id = %s", (employee_id,))


def list_technician_tickets(technician_id):
    return _ticket_query("WHERE t.assigned_technician_id = %s", (technician_id,))


def list_all_tickets(status=None, queue=None, priority=None):
    conditions = []
    params = []
    if status:
        conditions.append("t.status = %s")
        params.append(status.upper())
    if queue:
        conditions.append("t.queue = %s")
        params.append(queue)
    if priority:
        conditions.append("t.priority = %s")
        params.append(priority.upper())
    where_clause = ""
    if conditions:
        where_clause = "WHERE " + " AND ".join(conditions)
    return _ticket_query(where_clause, tuple(params))


def create_ticket(
    employee_id,
    subject,
    description,
    queue=None,
    priority="MEDIUM",
    ai_solution=None,
    ai_solved=False,
    ml_queue_confidence=None,
    ml_priority_confidence=None,
    model_type="CLASSICAL",
    model_version="WordChar-TFIDF-LinearSVC-v1.0"
):
    """Create a ticket, record ML prediction audit, and store its initial status."""
    # If ML prediction confidence was not provided, compute it via ML service
    ml_pred = None
    if ml_queue_confidence is None or ml_priority_confidence is None:
        try:
            ml_pred = predict_ticket(subject, description)
            if not queue:
                queue = ml_pred["queue"]
            if not priority:
                priority = ml_pred["priority"]
            if ml_queue_confidence is None:
                ml_queue_confidence = ml_pred["queue_confidence"]
            if ml_priority_confidence is None:
                ml_priority_confidence = ml_pred["priority_confidence"]
        except Exception:
            pass

    db = get_db()
    cursor = db.cursor()
    ticket_number = generate_ticket_number()
    while True:
        cursor.execute("SELECT id FROM tickets WHERE ticket_number = %s", (ticket_number,))
        if not cursor.fetchone():
            break
        ticket_number = generate_ticket_number()

    cursor.execute(
        """INSERT INTO tickets
           (ticket_number, employee_id, subject, description, queue, priority,
            status, ai_solution, ai_solved, ml_queue_confidence, ml_priority_confidence)
           VALUES (%s, %s, %s, %s, %s, %s, 'PENDING', %s, %s, %s, %s)""",
        (
            ticket_number,
            employee_id,
            subject,
            description,
            queue or None,
            priority or "MEDIUM",
            ai_solution,
            bool(ai_solved),
            ml_queue_confidence,
            ml_priority_confidence
        ),
    )
    ticket_id = cursor.lastrowid

    # Record in ticket_predictions table
    prediction_record = {
        "model_type": model_type,
        "queue": queue,
        "priority": priority,
        "queue_confidence": ml_queue_confidence,
        "priority_confidence": ml_priority_confidence,
        "model_version": model_version
    }
    record_ticket_prediction(cursor, ticket_id, prediction_record)

    cursor.execute(
        """INSERT INTO ticket_updates (ticket_id, user_id, old_status, new_status, comment)
           VALUES (%s, %s, NULL, 'PENDING', 'Ticket created.')""",
        (ticket_id, employee_id),
    )

    # In-app notifications
    _notify(cursor, employee_id, "Ticket Created", f"Your ticket #{ticket_number} was created in the {queue or 'General'} queue.")
    cursor.execute("SELECT id FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE'")
    admins = cursor.fetchall()
    for adm in admins:
        _notify(cursor, adm["id"], "New Support Ticket", f"Ticket #{ticket_number} was submitted by an employee.")

    db.commit()
    cursor.close()
    return ticket_id


def assign_ticket(ticket_id, technician_id, admin_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, full_name, status, role FROM users WHERE id = %s", (technician_id,))
    technician = cursor.fetchone()
    if not technician or technician["role"] != "TECHNICIAN" or technician["status"] != "ACTIVE":
        cursor.close()
        return False, "Choose an active technician."

    cursor.execute("SELECT employee_id, ticket_number, status FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        cursor.close()
        return False, "Ticket not found."
    if ticket["status"] in {"CLOSED", "RESOLVED"}:
        cursor.close()
        return False, "A resolved or closed ticket cannot be assigned."

    # A rejected assignment becomes available again when an administrator reassigns it.
    new_status = "PENDING" if ticket["status"] == "REJECTED" else ticket["status"]
    cursor.execute(
        "UPDATE tickets SET assigned_technician_id = %s, status = %s WHERE id = %s",
        (technician_id, new_status, ticket_id),
    )
    cursor.execute(
        """INSERT INTO ticket_updates (ticket_id, user_id, old_status, new_status, comment)
           VALUES (%s, %s, %s, %s, %s)""",
        (ticket_id, admin_id, ticket["status"], new_status, f"Assigned to {technician['full_name']}"),
    )
    _notify(cursor, technician_id, "Ticket assigned", f"You were assigned ticket {ticket['ticket_number']}.")
    _notify(cursor, ticket["employee_id"], "Technician assigned", f"A technician has been assigned to ticket {ticket['ticket_number']}.")
    db.commit()
    cursor.close()
    return True, "Technician assigned."


def transition_ticket(ticket_id, actor_id, actor_role, new_status, comment=""):
    """Apply only permitted ticket transitions and notify relevant participants."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        cursor.close()
        return False, "Ticket not found."
    old_status = ticket["status"]
    if actor_role != "ADMIN" and new_status not in STATUS_TRANSITIONS.get(old_status, set()):
        cursor.close()
        return False, f"Cannot change a {old_status.lower()} ticket to {new_status.lower()}."

    if actor_role == "EMPLOYEE":
        if ticket["employee_id"] != actor_id or new_status not in {"CLOSED", "REOPENED"}:
            cursor.close()
            return False, "You cannot make that change to this ticket."
    elif actor_role == "TECHNICIAN":
        if ticket["assigned_technician_id"] != actor_id or new_status not in {"ACCEPTED", "REJECTED", "IN_PROGRESS", "RESOLVED", "FAILED"}:
            cursor.close()
            return False, "Only the assigned technician can make that change."
    elif actor_role != "ADMIN":
        cursor.close()
        return False, "You do not have permission to update this ticket."

    timestamp_column = ""
    if new_status == "ACCEPTED":
        timestamp_column = ", accepted_at = CURRENT_TIMESTAMP"
    elif new_status == "IN_PROGRESS":
        timestamp_column = ", started_at = CURRENT_TIMESTAMP"
    elif new_status == "RESOLVED":
        timestamp_column = ", resolved_at = CURRENT_TIMESTAMP"
    elif new_status == "CLOSED":
        timestamp_column = ", closed_at = CURRENT_TIMESTAMP"

    cursor.execute(f"UPDATE tickets SET status = %s{timestamp_column} WHERE id = %s", (new_status, ticket_id))
    cursor.execute(
        """INSERT INTO ticket_updates (ticket_id, user_id, old_status, new_status, comment)
           VALUES (%s, %s, %s, %s, %s)""",
        (ticket_id, actor_id, old_status, new_status, comment.strip() or None),
    )

    label = new_status.replace("_", " ").title()
    if actor_role != "EMPLOYEE":
        _notify(cursor, ticket["employee_id"], "Ticket updated", f"Ticket {ticket['ticket_number']} is now {label}.")
    if actor_role == "EMPLOYEE" and ticket["assigned_technician_id"]:
        _notify(cursor, ticket["assigned_technician_id"], "Employee response", f"Ticket {ticket['ticket_number']} is now {label}.")
    db.commit()
    cursor.close()
    return True, f"Ticket marked as {label}."


def add_ticket_comment(ticket_id, user_id, comment):
    """Add a communication update or comment to a ticket without changing its status."""
    comment = (comment or "").strip()
    if not comment:
        return False, "Comment cannot be empty."

    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, employee_id, assigned_technician_id, status FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        cursor.close()
        return False, "Ticket not found."

    cursor.execute("SELECT id, role, status FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    if not user or user["status"] != "ACTIVE":
        cursor.close()
        return False, "Active account required."

    allowed = (
        user["role"] == "ADMIN"
        or (user["role"] == "EMPLOYEE" and ticket["employee_id"] == user_id)
        or (user["role"] == "TECHNICIAN" and ticket["assigned_technician_id"] == user_id)
    )
    if not allowed:
        cursor.close()
        return False, "You do not have permission to comment on this ticket."

    cursor.execute(
        """INSERT INTO ticket_updates (ticket_id, user_id, old_status, new_status, comment)
           VALUES (%s, %s, %s, %s, %s)""",
        (ticket_id, user_id, ticket["status"], ticket["status"], comment),
    )
    # Notify other party
    if user["role"] == "EMPLOYEE" and ticket["assigned_technician_id"]:
        _notify(cursor, ticket["assigned_technician_id"], "New comment on ticket", f"Employee added a comment to ticket #{ticket_id}.")
    elif user["role"] in {"TECHNICIAN", "ADMIN"}:
        _notify(cursor, ticket["employee_id"], "New update on ticket", f"Technician/Admin added an update to ticket #{ticket_id}.")

    db.commit()
    cursor.close()
    return True, "Comment added successfully."


def employee_can_access(ticket_id, employee_id):
    """Check whether an employee owns the ticket."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id FROM tickets WHERE id = %s AND employee_id = %s", (ticket_id, employee_id))
    row = cursor.fetchone()
    cursor.close()
    return row is not None


def technician_can_access(ticket_id, technician_id):
    """Check whether a technician is assigned to the ticket or it is an unassigned ticket in their department."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT t.id, t.assigned_technician_id, t.queue, u.department
        FROM tickets t
        LEFT JOIN users u ON u.id = %s
        WHERE t.id = %s
    """, (technician_id, ticket_id))
    row = cursor.fetchone()
    cursor.close()
    if not row:
        return False
    if row["assigned_technician_id"] == technician_id:
        return True
    if row["assigned_technician_id"] is None:
        tech_dept = (row["department"] or "").lower()
        t_queue = (row["queue"] or "").lower()
        if tech_dept and (tech_dept in t_queue or t_queue in tech_dept):
            return True
    return False


def list_unassigned_queue_tickets(department=None):
    """Retrieve unassigned pending tickets matching a department/queue."""
    where = "WHERE t.assigned_technician_id IS NULL AND t.status IN ('PENDING', 'REOPENED')"
    params = []
    if department:
        where += " AND (LOWER(t.queue) LIKE %s OR INSTR(%s, LOWER(t.queue)) > 0)"
        params.extend([f"%{department.lower()}%", department.lower()])
    return _ticket_query(where, tuple(params))


def claim_ticket(ticket_id, technician_id):
    """Allow a qualified technician to self-claim an unassigned ticket in their department."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, full_name, role, status, department FROM users WHERE id = %s", (technician_id,))
    tech = cursor.fetchone()
    if not tech or tech["role"] != "TECHNICIAN" or tech["status"] != "ACTIVE":
        cursor.close()
        return False, "Active technician account required."
    cursor.execute("SELECT id, ticket_number, employee_id, assigned_technician_id, status FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cursor.fetchone()
    if not ticket:
        cursor.close()
        return False, "Ticket not found."
    if ticket["assigned_technician_id"] is not None:
        cursor.close()
        return False, "Ticket is already assigned to another technician."
    if ticket["status"] in {"CLOSED", "RESOLVED"}:
        cursor.close()
        return False, "Cannot claim a closed or resolved ticket."

    cursor.execute(
        "UPDATE tickets SET assigned_technician_id = %s, status = 'ACCEPTED', accepted_at = CURRENT_TIMESTAMP WHERE id = %s",
        (technician_id, ticket_id)
    )
    cursor.execute(
        """INSERT INTO ticket_updates (ticket_id, user_id, old_status, new_status, comment)
           VALUES (%s, %s, %s, 'ACCEPTED', %s)""",
        (ticket_id, technician_id, ticket["status"], f"Claimed and accepted by {tech['full_name']}")
    )
    _notify(cursor, ticket["employee_id"], "Technician Assigned", f"{tech['full_name']} has claimed your ticket #{ticket['ticket_number']}.")
    _notify(cursor, technician_id, "Ticket Claimed", f"You claimed ticket #{ticket['ticket_number']}.")
    db.commit()
    cursor.close()
    return True, f"Successfully claimed ticket #{ticket['ticket_number']}."


def ticket_history(ticket_id):
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """SELECT tu.id, tu.ticket_id, tu.user_id, u.full_name, u.role,
                  tu.old_status, tu.new_status, tu.comment, tu.created_at
           FROM ticket_updates tu JOIN users u ON u.id = tu.user_id
           WHERE tu.ticket_id = %s ORDER BY tu.created_at ASC, tu.id ASC""",
        (ticket_id,),
    )
    history = cursor.fetchall()
    cursor.close()
    return history


def active_technicians():
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""SELECT id, full_name, department, employee_id FROM users
                      WHERE role = 'TECHNICIAN' AND status = 'ACTIVE' ORDER BY full_name""")
    technicians = cursor.fetchall()
    cursor.close()
    return technicians

