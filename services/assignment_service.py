"""
Intelligent Technician Assignment and Workload Balancing Service.

Responsibilities:
- Map ticket queues/departments to specialized technicians
- Balance workload across active IT technicians
- Provide workload insights for Admin/Manager
- Suggest optimal technicians for manual or automatic dispatch
"""

from database.database import get_db
from services.ticket_service import assign_ticket


def get_technician_workloads():
    """
    Retrieve all active technicians with their current active ticket counts.
    Active tickets are those with status not in ('RESOLVED', 'CLOSED').
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute("""
        SELECT
            u.id,
            u.full_name,
            u.email,
            u.department,
            u.employee_id,
            COUNT(CASE WHEN t.status NOT IN ('RESOLVED', 'CLOSED') THEN 1 END) AS active_tickets,
            COUNT(t.id) AS total_assigned_tickets
        FROM users u
        LEFT JOIN tickets t ON t.assigned_technician_id = u.id
        WHERE u.role = 'TECHNICIAN' AND u.status = 'ACTIVE'
        GROUP BY u.id, u.full_name, u.email, u.department, u.employee_id
        ORDER BY active_tickets ASC, u.full_name ASC
    """)
    workloads = cursor.fetchall()
    cursor.close()
    return workloads


def suggest_technician_for_ticket(ticket_id):
    """
    Recommend the best technician for a ticket based on:
    1. Matching technician department with the ticket's predicted queue.
    2. Minimizing active ticket workload.
    """
    db = get_db()
    cursor = db.cursor()
    cursor.execute("SELECT id, queue, priority, assigned_technician_id FROM tickets WHERE id = %s", (ticket_id,))
    ticket = cursor.fetchone()
    cursor.close()

    if not ticket:
        return None

    workloads = get_technician_workloads()
    if not workloads:
        return None

    queue = (ticket.get("queue") or "").lower()

    # Step 1: Filter by matching department
    dept_matches = []
    for tech in workloads:
        tech_dept = (tech.get("department") or "").lower()
        if tech_dept and (tech_dept in queue or queue in tech_dept):
            dept_matches.append(tech)

    # Step 2: Select candidate with least active tickets
    if dept_matches:
        dept_matches.sort(key=lambda x: x["active_tickets"])
        best = dept_matches[0]
        match_reason = f"Department Match ({best['department']}) with lowest load ({best['active_tickets']} active tickets)"
    else:
        # Fallback to least loaded technician overall
        best = workloads[0]
        match_reason = f"Lowest active workload ({best['active_tickets']} active tickets)"

    return {
        "technician": best,
        "reason": match_reason
    }


def auto_assign_ticket(ticket_id, admin_id):
    """
    Automatically assign an active technician to a pending ticket based on queue and workload.
    """
    suggestion = suggest_technician_for_ticket(ticket_id)
    if not suggestion:
        return False, "No active technicians available for assignment."

    tech_id = suggestion["technician"]["id"]
    return assign_ticket(ticket_id, tech_id, admin_id)
