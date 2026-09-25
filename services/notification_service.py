"""
Enterprise Notification & Email Dispatch Service for Phoenix Softech.

Handles:
- In-app notification creation in MySQL database
- Notification broadcasting to administrators and participants
- Secure OTP delivery for Password Reset
- Transactional email dispatch via SMTP with HTML/Text formats and comprehensive audit logging
"""

import os
import smtplib
import logging
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
from database.database import get_db

logger = logging.getLogger("helpdesk.notifications")
EMAIL_LOG_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "reports",
    "email_dispatch.log"
)


def create_notification(user_id, title, message, notification_type="TICKET"):
    """Insert an in-app notification record for a specific user."""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute(
            """INSERT INTO notifications (user_id, title, message, notification_type, is_read)
               VALUES (%s, %s, %s, %s, FALSE)""",
            (user_id, title, message, notification_type),
        )
        db.commit()
        cursor.close()
        return True
    except Exception as e:
        logger.error(f"Failed to create notification for user {user_id}: {e}")
        return False


def notify_admins(title, message, notification_type="SYSTEM"):
    """Broadcast an in-app notification to all active system administrators/managers."""
    try:
        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT id FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE'")
        admins = cursor.fetchall()
        for admin in admins:
            cursor.execute(
                """INSERT INTO notifications (user_id, title, message, notification_type, is_read)
                   VALUES (%s, %s, %s, %s, FALSE)""",
                (admin["id"], title, message, notification_type),
            )
        db.commit()
        cursor.close()
        return True
    except Exception as e:
        logger.error(f"Failed to notify admins: {e}")
        return False


def send_email_alert(recipient_email, subject, body_text, html_body=None):
    """
    Dispatch enterprise transactional email and record to audit log.
    If live SMTP is configured in Config, attempts transmission; otherwise logs to audit file.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = (
        f"[{timestamp}] EMAIL DISPATCH -> TO: {recipient_email} | "
        f"SUBJECT: {subject} | BODY: {body_text.strip()}\n"
    )

    # 1. Always record in audit log
    try:
        os.makedirs(os.path.dirname(EMAIL_LOG_PATH), exist_ok=True)
        with open(EMAIL_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(log_entry)
        logger.info(f"Dispatched email to {recipient_email}: {subject}")
    except Exception as e:
        logger.error(f"Failed to write to email audit log: {e}")

    # 2. Live SMTP dispatch if server configured
    # Check if recipient is a test domain (e.g., example.com, sample.com, .local)
    is_test_domain = any(
        recipient_email.lower().endswith(dom)
        for dom in ("@example.com", "@sample.com", ".local", "@test.com")
    )

    if Config.MAIL_SERVER and Config.MAIL_USERNAME and Config.MAIL_PASSWORD:
        if is_test_domain:
            logger.info(
                f"Test domain address detected ({recipient_email}); "
                f"logged to audit log, skipping external SMTP delivery."
            )
            return True

        try:
            msg = MIMEMultipart("alternative")
            sender_name = f"{Config.COMPANY_NAME} Support"
            msg["From"] = f"{sender_name} <{Config.MAIL_DEFAULT_SENDER}>"
            msg["To"] = recipient_email
            msg["Subject"] = subject

            # Plain text fallback
            msg.attach(MIMEText(body_text, "plain", "utf-8"))

            # HTML formatted content
            if html_body:
                msg.attach(MIMEText(html_body, "html", "utf-8"))

            timeout = getattr(Config, "MAIL_TIMEOUT_SECONDS", 10)
            with smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=timeout) as server:
                if Config.MAIL_USE_TLS:
                    server.starttls()
                server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
                server.send_message(msg)

            logger.info(f"Live SMTP email sent successfully to {recipient_email}")
            print(f"[LIVE SMTP DISPATCH] Successfully sent email to {recipient_email}")
        except Exception as smtp_err:
            logger.warning(
                f"SMTP dispatch failed ({smtp_err}), email recorded in local audit log."
            )
            print(f"[SMTP WARNING] Live SMTP delivery failed ({smtp_err}); fallback to local audit log.")

    return True


def send_otp_email(recipient_email, recipient_name, otp_code):
    """
    Generate and dispatch a branded OTP verification email for Password Reset.
    """
    subject = f"{Config.COMPANY_NAME} - Password Reset Verification Code: {otp_code}"

    body = (
        f"Dear {recipient_name},\n\n"
        f"You have requested to reset your password for the {Config.COMPANY_NAME} Enterprise Help Desk portal.\n\n"
        f"YOUR 6-DIGIT VERIFICATION CODE (OTP):\n"
        f"====================================\n"
        f"              {otp_code}\n"
        f"====================================\n\n"
        f"This code will expire in 10 minutes.\n"
        f"For security reasons, do not share this OTP with anyone.\n\n"
        f"If you did not initiate this password reset, please report this immediately to the "
        f"{Config.COMPANY_NAME} IT Security Manager.\n\n"
        f"Best regards,\n"
        f"{Config.COMPANY_NAME} IT Service Desk\n"
    )

    html = f"""<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Password Reset OTP</title>
</head>
<body style="margin: 0; padding: 0; background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; color: #1e293b;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" border="0" style="background-color: #f8fafc; padding: 40px 10px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" style="max-width: 540px; background-color: #ffffff; border-radius: 12px; overflow: hidden; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -2px rgba(0, 0, 0, 0.1); border: 1px solid #e2e8f0;">
          <tr>
            <td style="background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%); padding: 30px 40px; text-align: center;">
              <h1 style="color: #ffffff; font-size: 20px; font-weight: 700; margin: 0; letter-spacing: 0.5px;">
                🔥 {Config.COMPANY_NAME}
              </h1>
              <p style="color: #94a3b8; font-size: 13px; margin: 6px 0 0 0; text-transform: uppercase; letter-spacing: 1px;">
                Enterprise IT HelpDesk Security
              </p>
            </td>
          </tr>
          <tr>
            <td style="padding: 36px 40px;">
              <h2 style="font-size: 18px; font-weight: 600; color: #0f172a; margin-top: 0; margin-bottom: 16px;">
                Password Reset Verification
              </h2>
              <p style="font-size: 14px; line-height: 1.6; color: #475569; margin: 0 0 20px 0;">
                Hello <strong>{recipient_name}</strong>,
              </p>
              <p style="font-size: 14px; line-height: 1.6; color: #475569; margin: 0 0 24px 0;">
                We received a request to reset your password for your <strong>{Config.COMPANY_NAME}</strong> account. Use the verification code below to complete the process:
              </p>
              <div style="background-color: #eff6ff; border: 2px dashed #3b82f6; border-radius: 10px; padding: 20px; text-align: center; margin: 0 0 24px 0;">
                <span style="font-family: 'Courier New', Courier, monospace; font-size: 34px; font-weight: 800; letter-spacing: 8px; color: #1d4ed8;">
                  {otp_code}
                </span>
                <div style="font-size: 12px; color: #64748b; margin-top: 8px; font-weight: 500;">
                  ⏱️ Valid for 10 minutes only
                </div>
              </div>
              <div style="background-color: #fffbeb; border-left: 4px solid #f59e0b; padding: 12px 16px; border-radius: 4px; margin-bottom: 24px;">
                <p style="font-size: 13px; line-height: 1.5; color: #b45309; margin: 0;">
                  <strong>Security Advisory:</strong> Never share this code with anyone. {Config.COMPANY_NAME} support staff will never ask for your OTP.
                </p>
              </div>
              <p style="font-size: 13px; line-height: 1.5; color: #64748b; margin: 0;">
                If you did not request a password reset, please ignore this email or notify your <a href="mailto:admin@aihelpdesk.local" style="color: #2563eb; text-decoration: none;">IT Security Manager</a> immediately.
              </p>
            </td>
          </tr>
          <tr>
            <td style="background-color: #f1f5f9; padding: 20px 40px; text-align: center; border-top: 1px solid #e2e8f0;">
              <p style="font-size: 12px; color: #64748b; margin: 0 0 4px 0;">
                &copy; 2026 {Config.COMPANY_NAME}. All rights reserved.
              </p>
              <p style="font-size: 11px; color: #94a3b8; margin: 0;">
                Automated security notification &bull; Do not reply to this email
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""

    print(f"\n[PHOENIX SOFTECH EMAIL DISPATCH] Sent OTP '{otp_code}' to {recipient_email}")
    return send_email_alert(recipient_email, subject, body, html_body=html)
