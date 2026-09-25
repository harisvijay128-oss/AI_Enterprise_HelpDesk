import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database.database import get_db
from services.ticket_service import create_ticket, transition_ticket, add_ticket_comment, get_ticket, ticket_history
from services.assignment_service import suggest_technician_for_ticket, auto_assign_ticket, get_technician_workloads


class TestPhase2Features(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()

    def test_lifecycle_timestamps_and_comments(self):
        db = get_db()
        cursor = db.cursor()

        # Retrieve test users
        cursor.execute("SELECT id FROM users WHERE role = 'EMPLOYEE' AND status = 'ACTIVE' LIMIT 1")
        emp = cursor.fetchone()
        cursor.execute("SELECT id FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE' LIMIT 1")
        admin = cursor.fetchone()
        cursor.execute("SELECT id FROM users WHERE role = 'TECHNICIAN' AND status = 'ACTIVE' LIMIT 1")
        tech = cursor.fetchone()

        emp_id = emp["id"]
        admin_id = admin["id"]
        tech_id = tech["id"]

        # 1. Create ticket
        ticket_id = create_ticket(
            employee_id=emp_id,
            subject="Test Lifecycle Ticket for Timestamps",
            description="Testing accepted_at, started_at, resolved_at, closed_at and comments.",
            queue="IT Support",
            priority="HIGH"
        )
        self.assertIsNotNone(ticket_id)

        # Verify initial state
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "PENDING")
        self.assertIsNone(t["accepted_at"])
        self.assertIsNone(t["started_at"])

        # 2. Assign technician via assignment service
        suggestion = suggest_technician_for_ticket(ticket_id)
        self.assertIsNotNone(suggestion)
        self.assertIn("technician", suggestion)
        print(f"  [Assignment Test OK] Suggested: {suggestion['technician']['full_name']} - {suggestion['reason']}")

        ok, msg = auto_assign_ticket(ticket_id, admin_id)
        self.assertTrue(ok)

        # Re-fetch ticket to get assigned tech
        t = get_ticket(ticket_id)
        assigned_tech_id = t["assigned_technician_id"]

        # 3. Technician accepts ticket -> accepted_at
        ok, msg = transition_ticket(ticket_id, assigned_tech_id, "TECHNICIAN", "ACCEPTED", "Accepted by tech.")
        self.assertTrue(ok)
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "ACCEPTED")
        self.assertIsNotNone(t["accepted_at"])
        print("  [Timestamp Test OK] accepted_at populated:", t["accepted_at"])

        # 4. Technician starts work -> started_at
        ok, msg = transition_ticket(ticket_id, assigned_tech_id, "TECHNICIAN", "IN_PROGRESS", "Beginning diagnosis.")
        self.assertTrue(ok)
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "IN_PROGRESS")
        self.assertIsNotNone(t["started_at"])
        print("  [Timestamp Test OK] started_at populated:", t["started_at"])

        # 5. Add communication comment without changing status
        ok, msg = add_ticket_comment(ticket_id, assigned_tech_id, "Checking VPN certificates on employee workstation.")
        self.assertTrue(ok)
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "IN_PROGRESS")  # Status unchanged

        ok, msg = add_ticket_comment(ticket_id, emp_id, "Thank you, please let me know once reset.")
        self.assertTrue(ok)
        print("  [Comment Test OK] Successfully posted notes from technician and employee")

        # 6. Technician marks resolved -> resolved_at
        ok, msg = transition_ticket(ticket_id, assigned_tech_id, "TECHNICIAN", "RESOLVED", "Reinstalled VPN client profiles.")
        self.assertTrue(ok)
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "RESOLVED")
        self.assertIsNotNone(t["resolved_at"])
        print("  [Timestamp Test OK] resolved_at populated:", t["resolved_at"])

        # 7. Employee confirms resolution -> closed_at
        ok, msg = transition_ticket(ticket_id, emp_id, "EMPLOYEE", "CLOSED", "Confirmed working perfectly.")
        self.assertTrue(ok)
        t = get_ticket(ticket_id)
        self.assertEqual(t["status"], "CLOSED")
        self.assertIsNotNone(t["closed_at"])
        print("  [Timestamp Test OK] closed_at populated:", t["closed_at"])

        # Check full history audit trail
        history = ticket_history(ticket_id)
        self.assertGreaterEqual(len(history), 6)
        print(f"  [Audit History OK] Verified {len(history)} lifecycle update logs.")


if __name__ == "__main__":
    unittest.main()
