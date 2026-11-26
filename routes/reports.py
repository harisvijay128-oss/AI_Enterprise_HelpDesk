"""Admin Reports and Analytics Blueprint.

Aggregates system statistics, support queue workloads, resolution metrics,
employee complaints chat history (resolved vs unresolved), and Machine Learning
performance benchmarks with weekly, monthly, yearly, and custom date filtering.
"""

from pathlib import Path
import json
import csv
import io
from datetime import datetime, timedelta
from flask import Blueprint, render_template, request, jsonify, Response, session
from database.database import get_db
from utils.decorators import role_required
from utils.security import sanitize_csv_cell
from services.pdf_report_service import generate_executive_pdf_report

reports_bp = Blueprint("reports", __name__, url_prefix="/admin/reports")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
EXP_SUMMARY_PATH = PROJECT_ROOT / "reports" / "experiment_summary.json"


def _parse_date_filter(req):
    """
    Parse date range parameters from request.
    Supports:
      - 'all': All historical data
      - 'weekly': Last 7 days
      - 'monthly': Last 30 days
      - 'yearly': Last 365 days
      - 'custom': Custom start_date and end_date (YYYY-MM-DD)
    """
    raw_period = req.args.get("period") or req.args.get("date_filter") or "all"
    period = raw_period.lower().strip()
    start_date_str = req.args.get("start_date", "").strip()
    end_date_str = req.args.get("end_date", "").strip()

    now = datetime.now()
    start_dt = None
    end_dt = now

    if period == "weekly":
        start_dt = now - timedelta(days=7)
        label = "Last 7 Days (Weekly)"
    elif period == "monthly":
        start_dt = now - timedelta(days=30)
        label = "Last 30 Days (Monthly)"
    elif period == "yearly":
        start_dt = now - timedelta(days=365)
        label = "Last 365 Days (Yearly)"
    elif period == "custom" and start_date_str and end_date_str:
        try:
            start_dt = datetime.strptime(start_date_str, "%Y-%m-%d")
            # Set end_dt to end of the day
            end_dt = datetime.strptime(end_date_str, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
            label = f"Custom: {start_date_str} to {end_date_str}"
        except ValueError:
            period = "all"
            start_dt = None
            label = "All Time"
    else:
        period = "all"
        start_dt = None
        label = "All Time"

    start_str = start_dt.strftime("%Y-%m-%d") if start_dt else ""
    end_str = end_dt.strftime("%Y-%m-%d") if (start_dt or end_date_str) else now.strftime("%Y-%m-%d")

    return {
        "period": period,
        "start_dt": start_dt,
        "end_dt": end_dt,
        "start_str": start_str,
        "end_str": end_str,
        "label": label,
        "is_filtered": period != "all"
    }


def _date_clause(date_column, date_filter):
    """Construct SQL WHERE condition and params for a timestamp column."""
    if date_filter["start_dt"]:
        return f"{date_column} >= %s AND {date_column} <= %s", [date_filter["start_dt"], date_filter["end_dt"]]
    return "1=1", []


@reports_bp.route("")
@reports_bp.route("/")
@reports_bp.route("/index")
@reports_bp.route("/analytics")
@role_required("ADMIN")
def index():
    """Render comprehensive reports and analytics with date-filtered aggregates."""
    date_filter = _parse_date_filter(request)
    db = get_db()
    cursor = db.cursor()

    # Build SQL clauses for tickets and chat_sessions
    t_clause, t_params = _date_clause("t.created_at", date_filter)
    s_clause, s_params = _date_clause("s.created_at", date_filter)

    # -------------------------------------------------------------
    # 1. TICKET STATUS BREAKDOWN
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT status, COUNT(*) AS count
        FROM tickets t
        WHERE {t_clause}
        GROUP BY status
    """, tuple(t_params))
    status_counts = {row["status"]: row["count"] for row in cursor.fetchall()}

    # -------------------------------------------------------------
    # 2. SUPPORT QUEUE DISTRIBUTION
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT COALESCE(queue, 'Unassigned') AS queue_name, COUNT(*) AS count
        FROM tickets t
        WHERE {t_clause}
        GROUP BY queue
        ORDER BY count DESC
    """, tuple(t_params))
    queue_distribution = cursor.fetchall()

    # -------------------------------------------------------------
    # 3. PRIORITY DISTRIBUTION
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT COALESCE(priority, 'MEDIUM') AS priority_name, COUNT(*) AS count
        FROM tickets t
        WHERE {t_clause}
        GROUP BY priority
        ORDER BY count DESC
    """, tuple(t_params))
    priority_distribution = cursor.fetchall()

    # -------------------------------------------------------------
    # 4. OVERALL TOTAL COUNTS IN PERIOD
    # -------------------------------------------------------------
    cursor.execute(f"SELECT COUNT(*) AS total FROM tickets t WHERE {t_clause}", tuple(t_params))
    total_tickets = cursor.fetchone()["total"]

    cursor.execute(f"SELECT COUNT(*) AS total FROM chat_sessions s WHERE {s_clause}", tuple(s_params))
    total_chat_sessions = cursor.fetchone()["total"]

    p_clause, p_params = _date_clause("p.created_at", date_filter)
    cursor.execute(f"SELECT COUNT(*) AS total FROM ticket_predictions p WHERE {p_clause}", tuple(p_params))
    total_predictions = cursor.fetchone()["total"]

    cursor.execute(f"""
        SELECT AVG(ml_queue_confidence) AS avg_q_conf,
               AVG(ml_priority_confidence) AS avg_p_conf
        FROM tickets t
        WHERE ml_queue_confidence IS NOT NULL AND {t_clause}
    """, tuple(t_params))
    conf_row = cursor.fetchone()
    avg_queue_conf = round(float(conf_row["avg_q_conf"] or 0) * 100, 1)
    avg_prio_conf = round(float(conf_row["avg_p_conf"] or 0) * 100, 1)

    # -------------------------------------------------------------
    # 5. AVERAGE RESOLUTION TIME (MTTR) IN HOURS
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT AVG(TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at)) AS avg_res_mins
        FROM tickets t
        WHERE t.resolved_at IS NOT NULL AND {t_clause}
    """, tuple(t_params))
    res_time_row = cursor.fetchone()
    avg_res_mins = res_time_row["avg_res_mins"] if res_time_row and res_time_row["avg_res_mins"] else None
    if avg_res_mins is not None:
        hours = round(float(avg_res_mins) / 60.0, 1)
        avg_resolution_time_str = f"{hours} hrs" if hours >= 1.0 else f"{int(avg_res_mins)} mins"
    else:
        avg_resolution_time_str = "N/A"

    # -------------------------------------------------------------
    # 6. EMPLOYEE CHAT COMPLAINTS HISTORY (RESOLVED vs UNRESOLVED)
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT
            COUNT(*) AS total_chats,
            SUM(CASE WHEN s.resolution_status = 'RESOLVED' THEN 1 ELSE 0 END) AS resolved_by_ai,
            SUM(CASE WHEN s.resolution_status = 'ESCALATED' THEN 1 ELSE 0 END) AS escalated_to_ticket,
            SUM(CASE WHEN s.resolution_status = 'UNRESOLVED' THEN 1 ELSE 0 END) AS unresolved,
            SUM(CASE WHEN s.resolution_status = 'ACTIVE' THEN 1 ELSE 0 END) AS active_chats
        FROM chat_sessions s
        WHERE {s_clause}
    """, tuple(s_params))
    chat_summary_row = cursor.fetchone() or {}
    total_chats = chat_summary_row.get("total_chats") or 0
    resolved_by_ai = chat_summary_row.get("resolved_by_ai") or 0
    escalated_to_ticket = chat_summary_row.get("escalated_to_ticket") or 0
    unresolved_chats = chat_summary_row.get("unresolved") or 0
    active_chats = chat_summary_row.get("active_chats") or 0

    # AI Deflection Rate (% of chats resolved by AI without human technician ticket)
    closed_chats = resolved_by_ai + escalated_to_ticket + unresolved_chats
    if closed_chats > 0:
        deflection_rate = round((resolved_by_ai / closed_chats) * 100, 1)
    else:
        deflection_rate = 0.0

    chat_summary = {
        "total": total_chats,
        "resolved_by_ai": resolved_by_ai,
        "escalated_to_ticket": escalated_to_ticket,
        "unresolved": unresolved_chats,
        "active": active_chats,
        "deflection_rate": deflection_rate
    }

    # Detailed list of Employee Chat Complaints
    cursor.execute(f"""
        SELECT
            s.id,
            s.user_id,
            s.status,
            s.resolution_status,
            s.created_at,
            s.updated_at,
            s.resolved_at,
            s.ticket_id,
            u.full_name AS employee_name,
            u.email AS employee_email,
            u.department AS employee_department,
            t.ticket_number,
            t.queue AS ticket_queue,
            t.priority AS ticket_priority,
            t.status AS ticket_status,
            (SELECT COUNT(*) FROM chat_messages m WHERE m.session_id = s.id) AS msg_count,
            (SELECT message FROM chat_messages m WHERE m.session_id = s.id AND m.sender = 'EMPLOYEE' ORDER BY m.id ASC LIMIT 1) AS initial_complaint,
            (SELECT message FROM chat_messages m WHERE m.session_id = s.id AND m.sender = 'AI' ORDER BY m.id DESC LIMIT 1) AS last_ai_message
        FROM chat_sessions s
        JOIN users u ON u.id = s.user_id
        LEFT JOIN tickets t ON t.id = s.ticket_id
        WHERE {s_clause}
        ORDER BY s.created_at DESC
        LIMIT 100
    """, tuple(s_params))
    chat_complaints_history = cursor.fetchall()

    # -------------------------------------------------------------
    # 7. TICKETS HISTORY ANALYTICS LIST
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT
            t.id,
            t.ticket_number,
            t.subject,
            t.description,
            t.queue,
            t.priority,
            t.status,
            t.created_at,
            t.resolved_at,
            t.closed_at,
            t.ml_queue_confidence,
            t.ml_priority_confidence,
            e.full_name AS employee_name,
            e.department AS employee_department,
            tech.full_name AS technician_name,
            tech.technician_type AS technician_type,
            tech.organization AS technician_org,
            TIMESTAMPDIFF(MINUTE, t.created_at, COALESCE(t.resolved_at, t.closed_at, NOW())) AS duration_mins
        FROM tickets t
        JOIN users e ON e.id = t.employee_id
        LEFT JOIN users tech ON tech.id = t.assigned_technician_id
        WHERE {t_clause}
        ORDER BY t.created_at DESC
        LIMIT 100
    """, tuple(t_params))
    tickets_history = cursor.fetchall()

    # Format durations for template display
    for t in tickets_history:
        mins = t.get("duration_mins") or 0
        if mins >= 1440:
            t["duration_str"] = f"{round(mins / 1440.0, 1)} days"
        elif mins >= 60:
            t["duration_str"] = f"{round(mins / 60.0, 1)} hrs"
        else:
            t["duration_str"] = f"{mins} mins"

    # -------------------------------------------------------------
    # 8. TECHNICIAN WORKLOAD & PERFORMANCE
    # -------------------------------------------------------------
    cursor.execute(f"""
        SELECT
            u.id,
            u.full_name,
            u.email,
            u.department,
            u.technician_type,
            u.organization,
            COUNT(t.id) AS total_assigned,
            SUM(CASE WHEN t.status IN ('PENDING', 'ACCEPTED', 'IN_PROGRESS') THEN 1 ELSE 0 END) AS active_tickets,
            SUM(CASE WHEN t.status IN ('RESOLVED', 'CLOSED') THEN 1 ELSE 0 END) AS resolved_tickets,
            AVG(CASE WHEN t.resolved_at IS NOT NULL THEN TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at) ELSE NULL END) AS avg_res_mins
        FROM users u
        LEFT JOIN tickets t ON t.assigned_technician_id = u.id AND {t_clause}
        WHERE u.role = 'TECHNICIAN' AND u.status = 'ACTIVE'
        GROUP BY u.id, u.full_name, u.email, u.department, u.technician_type, u.organization
        ORDER BY resolved_tickets DESC, active_tickets DESC
    """, tuple(t_params))
    technician_workload = cursor.fetchall()

    for tech in technician_workload:
        t_mins = tech.get("avg_res_mins")
        if t_mins is not None:
            t_hours = round(float(t_mins) / 60.0, 1)
            tech["avg_res_str"] = f"{t_hours} hrs" if t_hours >= 1.0 else f"{int(t_mins)} mins"
        else:
            tech["avg_res_str"] = "—"

    # -------------------------------------------------------------
    # 9. KNOWLEDGE BASE EFFECTIVENESS REPORT
    # -------------------------------------------------------------
    cursor.execute("""
        SELECT id, kb_code, title, category, views_count, helpful_count, is_active
        FROM knowledge_base
        ORDER BY (views_count + helpful_count * 2) DESC
        LIMIT 10
    """)
    kb_performance = cursor.fetchall()

    cursor.close()

    # -------------------------------------------------------------
    # 10. ML EXPERIMENT SUMMARY
    # -------------------------------------------------------------
    ml_experiment = {}
    if EXP_SUMMARY_PATH.exists():
        try:
            with open(EXP_SUMMARY_PATH, "r", encoding="utf-8") as f:
                ml_experiment = json.load(f)
        except Exception:
            pass

    return render_template(
        "admin/reports.html",
        date_filter=date_filter,
        total_tickets=total_tickets,
        total_chat_sessions=total_chat_sessions,
        total_predictions=total_predictions,
        avg_queue_conf=avg_queue_conf,
        avg_prio_conf=avg_prio_conf,
        avg_resolution_time_str=avg_resolution_time_str,
        status_counts=status_counts,
        queue_distribution=queue_distribution,
        priority_distribution=priority_distribution,
        chat_summary=chat_summary,
        chat_complaints_history=chat_complaints_history,
        tickets_history=tickets_history,
        technician_workload=technician_workload,
        kb_performance=kb_performance,
        ml_experiment=ml_experiment
    )


# ============================================================
# CHAT TRANSCRIPT MODAL ENDPOINT (AJAX)
# ============================================================

@reports_bp.route("/chat-session/<int:session_id>")
@role_required("ADMIN")
def chat_session_transcript(session_id):
    """Return JSON details of a chat session including full messages history."""
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT
            s.id,
            s.user_id,
            s.session_token,
            s.status,
            s.resolution_status,
            s.created_at,
            s.updated_at,
            s.resolved_at,
            s.ticket_id,
            u.full_name AS employee_name,
            u.email AS employee_email,
            u.department AS employee_department,
            t.ticket_number,
            t.queue AS ticket_queue,
            t.priority AS ticket_priority,
            t.status AS ticket_status
        FROM chat_sessions s
        JOIN users u ON u.id = s.user_id
        LEFT JOIN tickets t ON t.id = s.ticket_id
        WHERE s.id = %s
    """, (session_id,))
    session_data = cursor.fetchone()

    if not session_data:
        cursor.close()
        return jsonify({"success": False, "error": "Chat session not found."}), 404

    cursor.execute("""
        SELECT sender, message, created_at
        FROM chat_messages
        WHERE session_id = %s
        ORDER BY created_at ASC, id ASC
    """, (session_id,))
    messages = cursor.fetchall()
    cursor.close()

    # Format timestamps
    session_dict = {
        "id": session_data["id"],
        "employee_name": session_data["employee_name"],
        "employee_email": session_data["employee_email"],
        "employee_department": session_data["employee_department"] or "General",
        "status": session_data["status"],
        "resolution_status": session_data["resolution_status"],
        "ticket_number": session_data["ticket_number"],
        "created_at": session_data["created_at"].strftime("%Y-%m-%d %H:%M:%S") if session_data["created_at"] else "",
        "resolved_at": session_data["resolved_at"].strftime("%Y-%m-%d %H:%M:%S") if session_data["resolved_at"] else "",
        "messages": [
            {
                "sender": m["sender"],
                "message": m["message"],
                "created_at": m["created_at"].strftime("%b %d, %I:%M %p") if m["created_at"] else ""
            }
            for m in messages
        ]
    }

    return jsonify({"success": True, "session": session_dict})


# ============================================================
# EXPORT CHAT COMPLAINTS REPORT (CSV)
# ============================================================

@reports_bp.route("/export/chats")
@role_required("ADMIN")
def export_chats_csv():
    """Export filtered Employee Chat Complaints Report to CSV."""
    date_filter = _parse_date_filter(request)
    db = get_db()
    cursor = db.cursor()
    s_clause, s_params = _date_clause("s.created_at", date_filter)

    cursor.execute(f"""
        SELECT
            s.id AS session_id,
            s.created_at,
            u.full_name AS employee_name,
            u.email AS employee_email,
            u.department AS employee_department,
            s.resolution_status,
            s.status AS session_status,
            t.ticket_number,
            t.queue AS ticket_queue,
            t.priority AS ticket_priority,
            (SELECT COUNT(*) FROM chat_messages m WHERE m.session_id = s.id) AS msg_count,
            (SELECT message FROM chat_messages m WHERE m.session_id = s.id AND m.sender = 'EMPLOYEE' ORDER BY m.id ASC LIMIT 1) AS initial_complaint,
            (SELECT message FROM chat_messages m WHERE m.session_id = s.id AND m.sender = 'AI' ORDER BY m.id DESC LIMIT 1) AS last_ai_message
        FROM chat_sessions s
        JOIN users u ON u.id = s.user_id
        LEFT JOIN tickets t ON t.id = s.ticket_id
        WHERE {s_clause}
        ORDER BY s.created_at DESC
    """, tuple(s_params))
    rows = cursor.fetchall()
    cursor.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Session ID",
        "Timestamp",
        "Employee Name",
        "Employee Email",
        "Department",
        "Resolution Status",
        "Initial Complaint",
        "Conversation Turns",
        "Linked Ticket",
        "Ticket Queue",
        "Ticket Priority",
        "Last AI Response"
    ])

    for r in rows:
        ts = r["created_at"].strftime("%Y-%m-%d %H:%M:%S") if r["created_at"] else ""
        writer.writerow([
            sanitize_csv_cell(r["session_id"]),
            sanitize_csv_cell(ts),
            sanitize_csv_cell(r["employee_name"]),
            sanitize_csv_cell(r["employee_email"]),
            sanitize_csv_cell(r["employee_department"] or "General"),
            sanitize_csv_cell(r["resolution_status"]),
            sanitize_csv_cell((r["initial_complaint"] or "").replace("\n", " ")),
            sanitize_csv_cell(r["msg_count"]),
            sanitize_csv_cell(r["ticket_number"] or "None (Self-Served)"),
            sanitize_csv_cell(r["ticket_queue"] or "N/A"),
            sanitize_csv_cell(r["ticket_priority"] or "N/A"),
            sanitize_csv_cell((r["last_ai_message"] or "").replace("\n", " ")[:200])
        ])

    output.seek(0)
    filename = f"chat_complaints_report_{date_filter['period']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ============================================================
# EXPORT TICKETS HISTORY REPORT (CSV)
# ============================================================

@reports_bp.route("/export/tickets")
@role_required("ADMIN")
def export_tickets_csv():
    """Export filtered Tickets History Analytics Report to CSV."""
    date_filter = _parse_date_filter(request)
    db = get_db()
    cursor = db.cursor()
    t_clause, t_params = _date_clause("t.created_at", date_filter)

    cursor.execute(f"""
        SELECT
            t.ticket_number,
            t.created_at,
            e.full_name AS employee_name,
            e.email AS employee_email,
            e.department AS employee_department,
            t.subject,
            t.queue,
            t.priority,
            t.status,
            tech.full_name AS technician_name,
            tech.technician_type,
            tech.organization AS technician_org,
            t.resolved_at,
            t.closed_at,
            TIMESTAMPDIFF(MINUTE, t.created_at, COALESCE(t.resolved_at, t.closed_at, NOW())) AS duration_mins,
            t.ml_queue_confidence,
            t.ml_priority_confidence
        FROM tickets t
        JOIN users e ON e.id = t.employee_id
        LEFT JOIN users tech ON tech.id = t.assigned_technician_id
        WHERE {t_clause}
        ORDER BY t.created_at DESC
    """, tuple(t_params))
    rows = cursor.fetchall()
    cursor.close()

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "Ticket Number",
        "Created At",
        "Employee Name",
        "Employee Email",
        "Department",
        "Subject",
        "Queue",
        "Priority",
        "Status",
        "Technician",
        "Technician Type",
        "Organization",
        "Resolved At",
        "Resolution Time (Minutes)",
        "ML Queue Confidence",
        "ML Priority Confidence"
    ])

    for r in rows:
        c_ts = r["created_at"].strftime("%Y-%m-%d %H:%M:%S") if r["created_at"] else ""
        r_ts = r["resolved_at"].strftime("%Y-%m-%d %H:%M:%S") if r["resolved_at"] else ""
        q_conf = f"{round(float(r['ml_queue_confidence']) * 100, 1)}%" if r["ml_queue_confidence"] else "N/A"
        p_conf = f"{round(float(r['ml_priority_confidence']) * 100, 1)}%" if r["ml_priority_confidence"] else "N/A"

        writer.writerow([
            sanitize_csv_cell(r["ticket_number"]),
            sanitize_csv_cell(c_ts),
            sanitize_csv_cell(r["employee_name"]),
            sanitize_csv_cell(r["employee_email"]),
            sanitize_csv_cell(r["employee_department"] or "General"),
            sanitize_csv_cell(r["subject"]),
            sanitize_csv_cell(r["queue"] or "General"),
            sanitize_csv_cell(r["priority"] or "MEDIUM"),
            sanitize_csv_cell(r["status"]),
            sanitize_csv_cell(r["technician_name"] or "Unassigned"),
            sanitize_csv_cell(r["technician_type"] or "N/A"),
            sanitize_csv_cell(r["technician_org"] or "Phoenix Softech"),
            sanitize_csv_cell(r_ts),
            sanitize_csv_cell(r["duration_mins"] or 0),
            sanitize_csv_cell(q_conf),
            sanitize_csv_cell(p_conf)
        ])

    output.seek(0)
    filename = f"tickets_history_report_{date_filter['period']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


# ============================================================
# EXPORT EXECUTIVE PERFORMANCE REPORT (PDF)
# ============================================================

@reports_bp.route("/export/pdf")
@role_required("ADMIN")
def export_pdf():
    """Export filtered Executive Performance & Analytics Report to PDF."""
    date_filter = _parse_date_filter(request)
    db = get_db()
    cursor = db.cursor()

    t_clause, t_params = _date_clause("t.created_at", date_filter)
    s_clause, s_params = _date_clause("s.created_at", date_filter)

    # 1. Ticket status breakdown
    cursor.execute(f"SELECT status, COUNT(*) AS count FROM tickets t WHERE {t_clause} GROUP BY status", tuple(t_params))
    status_counts = {row["status"]: row["count"] for row in cursor.fetchall()}

    # 2. Queue distribution
    cursor.execute(f"""
        SELECT COALESCE(queue, 'Unassigned') AS queue_name, COUNT(*) AS count
        FROM tickets t
        WHERE {t_clause}
        GROUP BY queue
        ORDER BY count DESC
    """, tuple(t_params))
    queue_distribution = cursor.fetchall()

    # 3. Priority distribution
    cursor.execute(f"""
        SELECT COALESCE(priority, 'MEDIUM') AS priority_name, COUNT(*) AS count
        FROM tickets t
        WHERE {t_clause}
        GROUP BY priority
        ORDER BY count DESC
    """, tuple(t_params))
    priority_distribution = cursor.fetchall()

    # 4. Totals & ML confidence
    cursor.execute(f"SELECT COUNT(*) AS total FROM tickets t WHERE {t_clause}", tuple(t_params))
    total_tickets = cursor.fetchone()["total"]

    cursor.execute(f"SELECT COUNT(*) AS total FROM chat_sessions s WHERE {s_clause}", tuple(s_params))
    total_chat_sessions = cursor.fetchone()["total"]

    cursor.execute(f"""
        SELECT AVG(ml_queue_confidence) AS avg_q_conf,
               AVG(ml_priority_confidence) AS avg_p_conf
        FROM tickets t
        WHERE ml_queue_confidence IS NOT NULL AND {t_clause}
    """, tuple(t_params))
    conf_row = cursor.fetchone()
    avg_queue_conf = round(float(conf_row["avg_q_conf"] or 0) * 100, 1) if conf_row else 0.0
    avg_prio_conf = round(float(conf_row["avg_p_conf"] or 0) * 100, 1) if conf_row else 0.0

    # 5. Average resolution time
    cursor.execute(f"""
        SELECT AVG(TIMESTAMPDIFF(MINUTE, t.created_at, t.resolved_at)) AS avg_res_mins
        FROM tickets t
        WHERE t.resolved_at IS NOT NULL AND {t_clause}
    """, tuple(t_params))
    res_time_row = cursor.fetchone()
    avg_res_mins = res_time_row["avg_res_mins"] if res_time_row and res_time_row["avg_res_mins"] else None
    if avg_res_mins is not None:
        hours = round(float(avg_res_mins) / 60.0, 1)
        avg_resolution_time_str = f"{hours} hrs" if hours >= 1.0 else f"{int(avg_res_mins)} mins"
    else:
        avg_resolution_time_str = "N/A"

    # 6. Chat deflection summary
    cursor.execute(f"""
        SELECT
            COUNT(*) AS total_chats,
            SUM(CASE WHEN s.resolution_status = 'RESOLVED' THEN 1 ELSE 0 END) AS resolved_by_ai,
            SUM(CASE WHEN s.resolution_status = 'ESCALATED' THEN 1 ELSE 0 END) AS escalated_to_ticket,
            SUM(CASE WHEN s.resolution_status = 'UNRESOLVED' THEN 1 ELSE 0 END) AS unresolved,
            SUM(CASE WHEN s.resolution_status = 'ACTIVE' THEN 1 ELSE 0 END) AS active_chats
        FROM chat_sessions s
        WHERE {s_clause}
    """, tuple(s_params))
    chat_summary_row = cursor.fetchone() or {}
    total_chats = int(chat_summary_row.get("total_chats") or 0)
    resolved_by_ai = int(chat_summary_row.get("resolved_by_ai") or 0)
    escalated_to_ticket = int(chat_summary_row.get("escalated_to_ticket") or 0)
    unresolved_chats = int(chat_summary_row.get("unresolved") or 0)

    closed_chats = resolved_by_ai + escalated_to_ticket + unresolved_chats
    deflection_rate = round((float(resolved_by_ai) / float(closed_chats) * 100.0), 1) if closed_chats > 0 else 0.0

    # 7. Recent tickets
    cursor.execute(f"""
        SELECT
            t.ticket_number,
            t.subject,
            t.queue,
            t.priority,
            t.status,
            tech.full_name AS technician_name,
            TIMESTAMPDIFF(MINUTE, t.created_at, COALESCE(t.resolved_at, t.closed_at, NOW())) AS duration_mins,
            t.created_at
        FROM tickets t
        LEFT JOIN users tech ON tech.id = t.assigned_technician_id
        WHERE {t_clause}
        ORDER BY t.created_at DESC
        LIMIT 20
    """, tuple(t_params))
    recent_tickets = cursor.fetchall()

    # 8. Recent chat sessions
    cursor.execute(f"""
        SELECT
            s.id AS session_id,
            e.full_name AS employee_name,
            (SELECT message FROM chat_messages m WHERE m.session_id = s.id AND m.sender = 'EMPLOYEE' ORDER BY m.id ASC LIMIT 1) AS initial_complaint,
            s.resolution_status,
            (SELECT COUNT(*) FROM chat_messages m WHERE m.session_id = s.id) AS msg_count,
            s.created_at
        FROM chat_sessions s
        JOIN users e ON e.id = s.user_id
        WHERE {s_clause}
        ORDER BY s.created_at DESC
        LIMIT 15
    """, tuple(s_params))
    recent_chats = cursor.fetchall()
    cursor.close()

    resolved_tickets_count = (status_counts.get("RESOLVED", 0) or 0) + (status_counts.get("CLOSED", 0) or 0)

    pdf_data = {
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "manager_name": session.get("full_name", "Phoenix Softech Manager (Admin)"),
        "date_filter": date_filter,
        "summary": {
            "total_chats": total_chats,
            "deflection_rate": deflection_rate,
            "resolved_by_ai": resolved_by_ai,
            "escalated_to_ticket": escalated_to_ticket,
            "unresolved_chats": unresolved_chats,
            "total_tickets": total_tickets,
            "resolved_tickets": resolved_tickets_count,
            "avg_resolution_time_str": avg_resolution_time_str,
            "avg_queue_conf": avg_queue_conf,
            "avg_prio_conf": avg_prio_conf,
            "status_counts": status_counts
        },
        "queue_distribution": queue_distribution,
        "priority_distribution": priority_distribution,
        "recent_tickets": recent_tickets,
        "recent_chats": recent_chats
    }

    pdf_bytes = generate_executive_pdf_report(pdf_data)
    filename = f"phoenix_executive_system_report_{date_filter['period']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

    return Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename={filename}",
            "Content-Type": "application/pdf"
        }
    )
