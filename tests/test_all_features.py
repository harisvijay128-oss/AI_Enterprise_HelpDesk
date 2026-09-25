"""End-to-end integration and unit tests for AI Enterprise Help Desk.

Tests ML Inference, RAG Knowledge Retrieval, Gemini AI, Ticket Lifecycle,
Employee AI Chatbot, Prediction Confirmation, and Admin Analytics.
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from app import app
from config import Config
from database.database import get_db
from utils.security import hash_password
from services.ml_service import predict_ticket
from services.rag_service import search_knowledge_base, format_rag_context
from services.gemini_service import summarize_complaint, generate_troubleshooting_response
from services.ticket_service import create_ticket, get_ticket


class TestAIHelpDesk(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True

    def test_01_ml_service_predictions(self):
        """Verify Machine Learning classification for queue and priority."""
        sample_cases = [
            ("Wi-Fi network connection down", "Cannot connect to the office wireless internet adapter failed."),
            ("Printer paper jam and driver error", "LaserJet printer is stuck in print spooler queue on Mac."),
            ("Outlook and Excel license error", "Microsoft 365 apps fail to launch and show unlicensed product.")
        ]
        for subject, desc in sample_cases:
            pred = predict_ticket(subject, desc)
            self.assertIn("queue", pred)
            self.assertIn("priority", pred)
            self.assertIn(pred["priority"], ["LOW", "MEDIUM", "HIGH", "CRITICAL"])
            self.assertGreater(pred["queue_confidence"], 0.0)
            self.assertGreater(pred["priority_confidence"], 0.0)
            print(f"  [ML Test OK] '{subject[:30]}...' -> Queue: {pred['queue']} ({pred['queue_confidence']*100:.1f}%), Priority: {pred['priority']}")

    def test_02_rag_service_retrieval(self):
        """Verify RAG searches return relevant enterprise IT solutions."""
        results = search_knowledge_base("vpn connection timeout mfa")
        self.assertGreater(len(results), 0)
        top = results[0]
        self.assertIn("VPN", top["title"])
        self.assertIn("resolution_steps", top)
        context = format_rag_context(results)
        self.assertIn("Relevant Enterprise Knowledge Base Articles", context)
        print(f"  [RAG Test OK] Found article: {top['title']} (Score: {top['score']})")

    def test_03_gemini_service_response(self):
        """Verify Gemini AI troubleshooting response generation."""
        rag_articles = search_knowledge_base("wifi disconnected")
        response = generate_troubleshooting_response(
            employee_name="TestEmployee",
            user_message="My laptop wifi disconnected",
            conversation_history=[],
            rag_articles=rag_articles
        )
        self.assertTrue(len(response) > 50)
        print(f"  [Gemini Test OK] Generated response ({len(response)} chars)")

    def test_04_complaint_summarizer(self):
        """Verify complaint summarizer extracts subject and description."""
        messages = [
            {"sender": "EMPLOYEE", "message": "My monitor shows No Signal when connected via HDMI."},
            {"sender": "AI", "message": "Have you tried unplugging the dock?"},
            {"sender": "EMPLOYEE", "message": "Yes I power-cycled the dock but still black screen."}
        ]
        subject, desc = summarize_complaint(messages)
        self.assertTrue(len(subject) > 5)
        self.assertIn("No Signal", subject)
        self.assertIn("power-cycled", desc)
        print(f"  [Summarizer Test OK] Subject: '{subject}'")

    def test_05_employee_login_and_chatbot_flow(self):
        """Test full employee chatbot dialogue and ticket confirmation flow."""
        with self.app.app_context():
            db = get_db()
            cur = db.cursor()
            cur.execute("UPDATE users SET password_hash = %s WHERE email = 'employee1@example.com'", (hash_password("Employee@12345"),))
            cur.execute("SELECT id FROM users WHERE email = 'employee1@example.com'")
            user_id = cur.fetchone()["id"]
            db.commit()
            cur.close()

        client = self.app.test_client()

        # 1. Login as employee
        login_resp = client.post("/auth/signin", data={
            "email": "employee1@example.com",
            "password": "Employee@12345"
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)

        # 2. Access chatbot page (auto-initializes session)
        chat_page = client.get("/chatbot")
        self.assertEqual(chat_page.status_code, 200)
        self.assertIn(b"AI Help Desk Assistant", chat_page.data)

        # Extract session_id from html
        html_text = chat_page.data.decode("utf-8")
        import re
        match = re.search(r'id="sessionId"\s+value="(\d+)"', html_text)
        self.assertIsNotNone(match, "Session ID input not found in chatbot page")
        session_id = int(match.group(1))

        # 3. Send chat message
        msg_resp = client.post("/chatbot/message", json={
            "session_id": session_id,
            "message": "My Cisco VPN connection fails with certificate error."
        })
        self.assertEqual(msg_resp.status_code, 200)
        msg_data = msg_resp.get_json()
        self.assertTrue(msg_data["success"])
        self.assertTrue(len(msg_data["ai_message"]) > 20)
        print(f"  [Chat Message Test OK] AI replied: {msg_data['ai_message'][:60]}...")

        # 4. Request ML prediction for escalation
        pred_resp = client.post("/chatbot/predict-escalation", json={
            "session_id": session_id
        })
        self.assertEqual(pred_resp.status_code, 200)
        pred_data = pred_resp.get_json()
        self.assertTrue(pred_data["success"])
        self.assertIn("predicted_queue", pred_data)
        self.assertIn("predicted_priority", pred_data)
        print(f"  [Escalation ML Test OK] Predicted: {pred_data['predicted_queue']} / {pred_data['predicted_priority']}")

        # 5. Employee confirms ticket creation
        ticket_confirm = client.post("/chatbot/confirm-ticket", data={
            "session_id": session_id,
            "subject": pred_data["subject"],
            "description": pred_data["description"],
            "queue": pred_data["predicted_queue"],
            "priority": pred_data["predicted_priority"],
            "queue_confidence": pred_data["queue_confidence"],
            "priority_confidence": pred_data["priority_confidence"],
            "ai_solution": pred_data["ai_solution"]
        }, follow_redirects=True)
        self.assertEqual(ticket_confirm.status_code, 200)
        self.assertIn(b"Ticket", ticket_confirm.data)
        print("  [Ticket Confirmation Test OK] Support ticket created and routed successfully!")

    def test_06_admin_analytics_and_reports(self):
        """Test admin reports and analytics page."""
        client = self.app.test_client()

        # Login as Admin
        login_resp = client.post("/auth/signin", data={
            "email": Config.ADMIN_EMAIL,
            "password": Config.ADMIN_PASSWORD
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)

        # Access Reports page
        reports_resp = client.get("/admin/reports")
        self.assertEqual(reports_resp.status_code, 200)
        self.assertIn(b"System Reports & Performance", reports_resp.data)
        self.assertIn(b"Support Queue Distribution", reports_resp.data)
        self.assertIn(b"Trained Machine Learning Models Summary", reports_resp.data)
        print("  [Admin Reports Test OK] Reports dashboard rendered with all metrics.")


if __name__ == "__main__":
    print("=" * 80)
    print("RUNNING AI ENTERPRISE HELPDESK SUITE")
    print("=" * 80)
    unittest.main()
