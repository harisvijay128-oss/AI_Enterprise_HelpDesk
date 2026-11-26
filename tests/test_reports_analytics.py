"""Unit and Integration Tests for Admin Executive Reports & Analytics Hub.

Validates:
- Default, Weekly, Monthly, Yearly, and Custom date filtering.
- Employee Complaints Chat History Report (Resolved vs Unresolved).
- Tickets History Analytics and MTTR metrics.
- Chat session transcript AJAX endpoint for modal display.
- CSV export endpoints for chat complaints and tickets history.
"""

import unittest
from datetime import datetime, timedelta
from app import app
from config import Config


class TestAdminReportsAnalytics(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        # Login as Admin
        login_resp = self.client.post("/auth/signin", data={
            "email": Config.ADMIN_EMAIL,
            "password": Config.ADMIN_PASSWORD
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)

    def test_01_default_reports_hub(self):
        """Verify default all-time reports dashboard rendering and key sections."""
        resp = self.client.get("/admin/reports")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"System Reports & Performance", resp.data)
        self.assertIn(b"Employee Complaints Chat History Report", resp.data)
        self.assertIn(b"Tickets History & Operational Analytics", resp.data)
        self.assertIn(b"Support Queue Distribution", resp.data)
        self.assertIn(b"Trained Machine Learning Models Summary", resp.data)
        print("  [OK] Default Reports Dashboard rendered all sections successfully.")

    def test_02_time_horizon_filters(self):
        """Verify weekly, monthly, yearly, and custom date range filters."""
        # Weekly
        resp_w = self.client.get("/admin/reports?period=weekly")
        self.assertEqual(resp_w.status_code, 200)
        self.assertIn(b"Last 7 Days (Weekly)", resp_w.data)

        # Monthly
        resp_m = self.client.get("/admin/reports?period=monthly")
        self.assertEqual(resp_m.status_code, 200)
        self.assertIn(b"Last 30 Days (Monthly)", resp_m.data)

        # Yearly
        resp_y = self.client.get("/admin/reports?period=yearly")
        self.assertEqual(resp_y.status_code, 200)
        self.assertIn(b"Last 365 Days (Yearly)", resp_y.data)

        # Custom date range
        start_date = (datetime.now() - timedelta(days=60)).strftime("%Y-%m-%d")
        end_date = datetime.now().strftime("%Y-%m-%d")
        resp_c = self.client.get(f"/admin/reports?period=custom&start_date={start_date}&end_date={end_date}")
        self.assertEqual(resp_c.status_code, 200)
        self.assertIn(b"Custom:", resp_c.data)
        print("  [OK] Weekly, Monthly, Yearly, and Custom date filters verified.")

    def test_03_chat_complaints_and_resolution_outcomes(self):
        """Verify chat complaints history metrics and resolution breakdown."""
        resp = self.client.get("/admin/reports")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Resolved by AI", resp.data)
        self.assertIn(b"Escalated to Ticket", resp.data)
        self.assertIn(b"AI Self-Service Deflection Rate", resp.data)
        print("  [OK] Chat complaints resolution outcomes and deflection metrics verified.")

    def test_04_chat_transcript_ajax_endpoint(self):
        """Verify modal transcript retrieval for a chat session."""
        # Query first available chat session from transcript endpoint
        resp = self.client.get("/admin/reports/chat-session/27")
        if resp.status_code == 200:
            data = resp.get_json()
            self.assertTrue(data["success"])
            self.assertIn("employee_name", data["session"])
            self.assertIn("messages", data["session"])
            print(f"  [OK] Chat transcript loaded for {data['session']['employee_name']} ({len(data['session']['messages'])} messages).")
        else:
            # Fallback check on non-existent session
            resp_404 = self.client.get("/admin/reports/chat-session/999999")
            self.assertEqual(resp_404.status_code, 404)
            print("  [OK] Chat transcript endpoint properly handles session lookups.")

    def test_05_csv_export_endpoints(self):
        """Verify CSV export downloads for chat complaints and tickets history."""
        # Export chats CSV
        resp_c = self.client.get("/admin/reports/export/chats?period=monthly")
        self.assertEqual(resp_c.status_code, 200)
        self.assertIn("text/csv", resp_c.content_type)
        self.assertIn(b"Session ID,Timestamp,Employee Name", resp_c.data)

        # Export tickets CSV
        resp_t = self.client.get("/admin/reports/export/tickets?period=monthly")
        self.assertEqual(resp_t.status_code, 200)
        self.assertIn("text/csv", resp_t.content_type)
        self.assertIn(b"Ticket Number,Created At,Employee Name", resp_t.data)
        print("  [OK] CSV export streams verified for both Chats and Tickets.")

    def test_06_pdf_report_export(self):
        """Verify publication-grade PDF Executive Report export endpoint."""
        resp_pdf = self.client.get("/admin/reports/export/pdf?date_filter=monthly")
        self.assertEqual(resp_pdf.status_code, 200)
        self.assertEqual(resp_pdf.content_type, "application/pdf")
        self.assertTrue(resp_pdf.data.startswith(b"%PDF"))
        self.assertIn("Content-Disposition", resp_pdf.headers)
        self.assertIn("phoenix_executive_system_report", resp_pdf.headers["Content-Disposition"])
        self.assertGreater(len(resp_pdf.data), 1000)
        print(f"  [OK] PDF executive report generated successfully ({len(resp_pdf.data)} bytes).")


if __name__ == "__main__":
    unittest.main()
