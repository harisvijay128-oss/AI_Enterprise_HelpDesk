import secrets


def generate_ticket_number():
    """Generate a readable ticket number."""
    token = secrets.token_hex(4).upper()
    return f"TKT-{token}"


def generate_session_token():
    """Generate a secure chatbot session token."""
    return secrets.token_urlsafe(32)