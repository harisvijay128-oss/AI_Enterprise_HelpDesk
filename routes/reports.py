"""Admin Reports and Analytics Blueprint.

Aggregates system statistics, support queue workloads, resolution metrics,
and Machine Learning performance benchmarks.
"""

from pathlib import Path
import json
from flask import Blueprint, render_template
from database.database import get_db
from utils.decorators import role_required

reports_bp = Blueprint("reports", __name__, url_prefix="/admin/reports")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXP_SUMMARY_PATH = PROJECT_ROOT / "reports" / "experiment_summary.json"


@reports_bp.route("")
@reports_bp.route("/")
@role_required("ADMIN")
def index():
    db = get_db()
    cursor = db.cursor()

    # 1. Ticket status breakdown
    cursor.execute("""
        SELECT status, COUNT(*) AS count
        FROM tickets
        GROUP BY status
    """)
    status_counts = {row["status"]: row["count"] for row in cursor.fetchall()}

    # 2. Queue distribution
    cursor.execute("""
        SELECT COALESCE(queue, 'Unassigned') AS queue_name, COUNT(*) AS count
        FROM tickets
        GROUP BY queue
        ORDER BY count DESC
    """)
    queue_distribution = cursor.fetchall()

    # 3. Priority distribution
    cursor.execute("""
        SELECT COALESCE(priority, 'MEDIUM') AS priority_name, COUNT(*) AS count
        FROM tickets
        GROUP BY priority
        ORDER BY count DESC
    """)
    priority_distribution = cursor.fetchall()

    # 4. Technician workload
    cursor.execute("""
        SELECT u.id, u.full_name, u.department,
               COUNT(t.id) AS total_assigned,
               SUM(CASE WHEN t.status IN ('PENDING', 'ACCEPTED', 'IN_PROGRESS') THEN 1 ELSE 0 END) AS active_tickets,
               SUM(CASE WHEN t.status IN ('RESOLVED', 'CLOSED') THEN 1 ELSE 0 END) AS resolved_tickets
        FROM users u
        LEFT JOIN tickets t ON t.assigned_technician_id = u.id
        WHERE u.role = 'TECHNICIAN' AND u.status = 'ACTIVE'
        GROUP BY u.id, u.full_name, u.department
        ORDER BY active_tickets DESC
    """)
    technician_workload = cursor.fetchall()

    # 5. Overall counts
    cursor.execute("SELECT COUNT(*) AS total FROM tickets")
    total_tickets = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM chat_sessions")
    total_chat_sessions = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(*) AS total FROM ticket_predictions")
    total_predictions = cursor.fetchone()["total"]

    cursor.execute("SELECT AVG(ml_queue_confidence) AS avg_q_conf, AVG(ml_priority_confidence) AS avg_p_conf FROM tickets WHERE ml_queue_confidence IS NOT NULL")
    conf_row = cursor.fetchone()
    avg_queue_conf = round(float(conf_row["avg_q_conf"] or 0) * 100, 1)
    avg_prio_conf = round(float(conf_row["avg_p_conf"] or 0) * 100, 1)

    cursor.close()

    # 6. ML Model Experiment Summary
    ml_experiment = {}
    if EXP_SUMMARY_PATH.exists():
        try:
            with open(EXP_SUMMARY_PATH, "r", encoding="utf-8") as f:
                ml_experiment = json.load(f)
        except Exception:
            pass

    return render_template(
        "admin/reports.html",
        total_tickets=total_tickets,
        total_chat_sessions=total_chat_sessions,
        total_predictions=total_predictions,
        avg_queue_conf=avg_queue_conf,
        avg_prio_conf=avg_prio_conf,
        status_counts=status_counts,
        queue_distribution=queue_distribution,
        priority_distribution=priority_distribution,
        technician_workload=technician_workload,
        ml_experiment=ml_experiment
    )
