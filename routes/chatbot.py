"""AI Help Desk Chatbot Route for Employee Troubleshooting and Ticket Escalation.

Handles employee conversational interaction, RAG knowledge retrieval, Gemini responses,
and Machine Learning prediction confirmation before ticket submission.
"""

from flask import Blueprint, render_template, request, session, jsonify, redirect, url_for, flash
from database.database import get_db
from utils.decorators import role_required
from utils.helpers import generate_session_token
from utils.security import sanitize_text, check_rate_limit
from services.rag_service import search_knowledge_base
from services.gemini_service import (
    generate_troubleshooting_response,
    summarize_complaint,
    has_genuine_complaint,
    is_genuine_complaint,
    is_ticket_creation_request,
)
from services.ml_service import predict_ticket
from services.ticket_service import create_ticket

chatbot_bp = Blueprint("chatbot", __name__, url_prefix="/chatbot")


def _get_or_create_session(user_id):
    """Retrieve the latest active session or create a new one."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """SELECT * FROM chat_sessions
           WHERE user_id = %s AND status = 'ACTIVE'
           ORDER BY updated_at DESC LIMIT 1""",
        (user_id,),
    )
    current_session = cursor.fetchone()

    if not current_session:
        token = generate_session_token()
        cursor.execute(
            """INSERT INTO chat_sessions (user_id, session_token, status)
               VALUES (%s, %s, 'ACTIVE')""",
            (user_id, token),
        )
        db.commit()
        cursor.execute("SELECT * FROM chat_sessions WHERE id = %s", (cursor.lastrowid,))
        current_session = cursor.fetchone()

    cursor.close()
    return current_session


def _get_session_messages(session_id):
    """Get all messages for a session in chronological order."""
    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """SELECT sender, message, created_at FROM chat_messages
           WHERE session_id = %s
           ORDER BY created_at ASC, id ASC""",
        (session_id,),
    )
    messages = cursor.fetchall()
    cursor.close()
    return messages


@chatbot_bp.route("")
@chatbot_bp.route("/")
@role_required("EMPLOYEE")
def index():
    """Render the AI Help Desk chatbot conversation interface."""
    user_id = session["user_id"]
    current_session = _get_or_create_session(user_id)
    messages = _get_session_messages(current_session["id"])

    # Standard available queues for employee review dropdown
    available_queues = [
        "IT Support",
        "Technical Support",
        "Network",
        "Hardware",
        "Software",
        "Billing and Payments",
        "Customer Service",
        "Human Resources",
        "Product Support",
        "Service Outages and Maintenance"
    ]

    return render_template(
        "employee/chatbot.html",
        chat_session=current_session,
        messages=messages,
        available_queues=available_queues
    )


@chatbot_bp.route("/message", methods=["POST"])
@role_required("EMPLOYEE")
def send_message():
    """Process an employee complaint message via RAG and Gemini AI."""
    user_id = session["user_id"]
    allowed, wait_sec = check_rate_limit("chatbot_msg", str(user_id), max_requests=30, window_seconds=60)
    if not allowed:
        return jsonify({"success": False, "error": f"Rate limit reached. Please wait {wait_sec}s."}), 429

    data = request.get_json(silent=True) or request.form
    user_text = sanitize_text(data.get("message") or "", max_length=2000)
    try:
        session_id = int(data.get("session_id"))
    except (TypeError, ValueError):
        return jsonify({"success": False, "error": "Invalid chat session."}), 400

    if not user_text:
        return jsonify({"success": False, "error": "Message cannot be empty."}), 400

    db = get_db()
    cursor = db.cursor()

    # Validate session ownership
    cursor.execute(
        "SELECT id, status FROM chat_sessions WHERE id = %s AND user_id = %s",
        (session_id, user_id),
    )
    s_row = cursor.fetchone()
    if not s_row:
        cursor.close()
        return jsonify({"success": False, "error": "Invalid chat session."}), 403

    # If session was closed, reopen it
    if s_row["status"] != "ACTIVE":
        cursor.execute("UPDATE chat_sessions SET status = 'ACTIVE' WHERE id = %s", (session_id,))

    # Record EMPLOYEE message
    cursor.execute(
        "INSERT INTO chat_messages (session_id, sender, message) VALUES (%s, 'EMPLOYEE', %s)",
        (session_id, user_text),
    )
    db.commit()

    # Fetch conversation history
    history = _get_session_messages(session_id)
    genuine_complaint_present = has_genuine_complaint(history)

    if is_ticket_creation_request(user_text) and not genuine_complaint_present:
        rag_articles = []
        ai_response = (
            "I cannot consider casual conversation (such as greetings like \"hi\", small talk like \"how are you\", "
            "or thank-you messages) as a support complaint to create a ticket.\n\n"
            "Please describe the actual IT, hardware, software, network, or workplace issue you are experiencing, "
            "and I will help troubleshoot it or escalate it into a support ticket."
        )
    else:
        # 1. RAG Knowledge Retrieval
        rag_articles = search_knowledge_base(user_text, top_k=2)

        # 2. Gemini Generative AI Response
        ai_response = generate_troubleshooting_response(
            employee_name=session.get("full_name", "Employee"),
            user_message=user_text,
            conversation_history=history,
            rag_articles=rag_articles,
        )

    # Record AI message
    cursor.execute(
        "INSERT INTO chat_messages (session_id, sender, message) VALUES (%s, 'AI', %s)",
        (session_id, ai_response),
    )
    cursor.execute(
        "UPDATE chat_sessions SET updated_at = CURRENT_TIMESTAMP WHERE id = %s",
        (session_id,),
    )
    db.commit()
    cursor.close()

    return jsonify({
        "success": True,
        "ai_message": ai_response,
        "reply": ai_response,
        "matched_articles": [a.get("title") for a in rag_articles],
        "can_escalate": genuine_complaint_present,
    })


@chatbot_bp.route("/predict-escalation", methods=["POST"])
@role_required("EMPLOYEE")
def predict_escalation():
    """Run ML inference on the complaint to predict Queue and Priority before ticket creation."""
    data = request.get_json(silent=True) or request.form
    session_id = data.get("session_id")
    user_id = session["user_id"]

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        "SELECT id FROM chat_sessions WHERE id = %s AND user_id = %s",
        (session_id, user_id),
    )
    if not cursor.fetchone():
        cursor.close()
        return jsonify({"success": False, "error": "Session not found."}), 404

    messages = _get_session_messages(session_id)
    cursor.close()

    if not messages:
        return jsonify({"success": False, "error": "No messages in conversation to analyze."}), 400

    if not has_genuine_complaint(messages):
        return jsonify({
            "success": False,
            "is_non_complaint": True,
            "error": (
                "This chat does not contain a genuine IT or workplace complaint "
                "(casual greetings, small talk, or thank-you messages cannot be turned into a ticket). "
                "Please describe an actual issue first."
            ),
        }), 400

    # Extract subject & description from dialogue
    subject, description = summarize_complaint(messages)

    # Extract last AI solution provided
    ai_solution = ""
    for m in reversed(messages):
        if m.get("sender") == "AI":
            ai_solution = m.get("message", "")
            break

    # Run Machine Learning models for Queue and Priority
    ml_result = predict_ticket(subject, description)

    return jsonify({
        "success": True,
        "subject": subject,
        "description": description,
        "predicted_queue": ml_result["queue"],
        "queue_confidence": ml_result["queue_confidence"],
        "predicted_priority": ml_result["priority"],
        "priority_confidence": ml_result["priority_confidence"],
        "ai_solution": ai_solution
    })


@chatbot_bp.route("/confirm-ticket", methods=["POST"])
@role_required("EMPLOYEE")
def confirm_ticket():
    """Employee confirms the ML prediction and creates the ticket."""
    user_id = session["user_id"]
    allowed, wait_sec = check_rate_limit("confirm_ticket", str(user_id), max_requests=20, window_seconds=60)
    if not allowed:
        return jsonify({"success": False, "error": f"Too many submissions. Please wait {wait_sec}s."}), 429

    data = request.get_json(silent=True) or request.form
    subject = sanitize_text(data.get("subject") or "", max_length=255)
    description = sanitize_text(data.get("description") or "", max_length=4000)
    queue = sanitize_text(data.get("queue") or "", max_length=100)
    priority = sanitize_text(data.get("priority") or "MEDIUM", max_length=20).upper()
    ai_solution = sanitize_text(data.get("ai_solution") or "", max_length=4000)
    session_id = data.get("session_id")

    try:
        queue_conf = float(data.get("queue_confidence", "0"))
    except (ValueError, TypeError):
        queue_conf = 0.5

    try:
        prio_conf = float(data.get("priority_confidence", "0"))
    except (ValueError, TypeError):
        prio_conf = 0.5

    if not subject or not description:
        if request.is_json:
            return jsonify({"success": False, "error": "Subject and description are required."}), 400
        flash("Subject and description are required.", "danger")
        return redirect(url_for("chatbot.index"))

    if not is_genuine_complaint(subject) and not is_genuine_complaint(description):
        err_msg = (
            "Cannot create a support ticket: casual messages (greetings, small talk, or thank-you notes) "
            "cannot be considered a complaint. Please describe an actual IT or workplace issue."
        )
        if request.is_json:
            return jsonify({"success": False, "is_non_complaint": True, "error": err_msg}), 400
        flash(err_msg, "warning")
        return redirect(url_for("chatbot.index"))

    # Create ticket with ML prediction audit
    ticket_id = create_ticket(
        employee_id=user_id,
        subject=subject,
        description=description,
        queue=queue,
        priority=priority if priority in {"LOW", "MEDIUM", "HIGH", "CRITICAL"} else "MEDIUM",
        ai_solution=ai_solution or None,
        ai_solved=False,
        ml_queue_confidence=queue_conf,
        ml_priority_confidence=prio_conf,
    )

    # Close chat session and mark as ESCALATED with ticket reference
    if session_id:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """UPDATE chat_sessions
               SET status = 'CLOSED', resolution_status = 'ESCALATED', ticket_id = %s
               WHERE id = %s AND user_id = %s""",
            (ticket_id, session_id, user_id),
        )
        db.commit()
        cursor.close()

    if request.is_json:
        return jsonify({
            "success": True,
            "ticket_id": ticket_id,
            "queue": queue,
            "priority": priority,
            "redirect_url": url_for("employee.ticket_detail", ticket_id=ticket_id)
        })

    flash(
        f"Your support ticket #{ticket_id} has been created and routed to the {queue} team!",
        "success"
    )
    return redirect(url_for("employee.ticket_detail", ticket_id=ticket_id))


@chatbot_bp.route("/resolve", methods=["POST"])
@role_required("EMPLOYEE")
def resolve_issue():
    """Mark issue resolved by AI assistance without creating a ticket."""
    data = request.get_json(silent=True) or request.form
    session_id = data.get("session_id")
    user_id = session["user_id"]

    db = get_db()
    cursor = db.cursor()
    cursor.execute(
        """UPDATE chat_sessions
           SET status = 'CLOSED', resolution_status = 'RESOLVED', resolved_at = CURRENT_TIMESTAMP
           WHERE id = %s AND user_id = %s""",
        (session_id, user_id),
    )
    cursor.execute(
        "INSERT INTO chat_messages (session_id, sender, message) VALUES (%s, 'AI', %s)",
        ("Wonderful! I am glad the troubleshooting steps resolved your issue. Feel free to start a new chat if you ever need technical help again.",),
    )
    db.commit()
    # Record helpful feedback on the matched RAG article
    try:
        from services.rag_service import record_helpful_feedback
        cursor.execute(
            "SELECT message FROM chat_messages WHERE session_id = %s AND sender = 'EMPLOYEE' ORDER BY id DESC LIMIT 1",
            (session_id,)
        )
        last_emp_msg = cursor.fetchone()
        if last_emp_msg:
            matched_arts = search_knowledge_base(last_emp_msg["message"], top_k=1)
            if matched_arts:
                record_helpful_feedback(matched_arts[0].get("id") or matched_arts[0].get("kb_code"))
    except Exception:
        pass

    return jsonify({"success": True, "message": "Issue marked as resolved by AI!"})


@chatbot_bp.route("/new-session", methods=["POST"])
@role_required("EMPLOYEE")
def new_session():
    """Start a fresh chat session."""
    user_id = session["user_id"]
    db = get_db()
    cursor = db.cursor()
    # Close any active session
    cursor.execute(
        "UPDATE chat_sessions SET status = 'CLOSED' WHERE user_id = %s AND status = 'ACTIVE'",
        (user_id,),
    )
    # Create new session
    token = generate_session_token()
    cursor.execute(
        "INSERT INTO chat_sessions (user_id, session_token, status) VALUES (%s, %s, 'ACTIVE')",
        (user_id, token),
    )
    db.commit()
    cursor.close()

    flash("Started a new AI help desk session.", "info")
    return redirect(url_for("chatbot.index"))
