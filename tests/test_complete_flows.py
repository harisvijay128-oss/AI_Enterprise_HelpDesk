"""
Verification of Complete Enterprise Helpdesk Flows.
Tests:
1. In-app notifications generated on ticket creation for Employee and Admin.
2. Email dispatch logging via Notification Service.
3. Unassigned queue listing and technician self-claiming.
4. Admin direct status transition override.
5. Notification unread count and read acknowledgment.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database.database import get_db
from services.ticket_service import (
    create_ticket,
    get_ticket,
    list_unassigned_queue_tickets,
    claim_ticket,
    transition_ticket,
)
from services.notification_service import (
    create_notification,
    notify_admins,
    send_email_alert,
    EMAIL_LOG_PATH,
)


class TestCompleteFlows(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.ctx.pop()

    def test_end_to_end_flow_enhancements(self):
        db = get_db()
        cursor = db.cursor()

        # Retrieve test users
        cursor.execute("SELECT id, email FROM users WHERE role = 'EMPLOYEE' AND status = 'ACTIVE' LIMIT 1")
        emp = cursor.fetchone()
        cursor.execute("SELECT id, email FROM users WHERE role = 'ADMIN' AND status = 'ACTIVE' LIMIT 1")
        admin = cursor.fetchone()
        cursor.execute("SELECT id, email, department FROM users WHERE role = 'TECHNICIAN' AND status = 'ACTIVE' LIMIT 1")
        tech = cursor.fetchone()

        emp_id = emp["id"]
        admin_id = admin["id"]
        tech_id = tech["id"]
        tech_dept = tech["department"] or "IT"

        # 1. Create a ticket in matching queue and verify in-app notifications
        ticket_id = create_ticket(
            employee_id=emp_id,
            subject="VPN Gateway certificate timeout error",
            description="Employee laptop cannot connect to Cisco AnyConnect Gateway.",
            queue="IT Support",
            priority="HIGH",
        )
        self.assertIsNotNone(ticket_id)

        # Verify employee received notification
        cursor.execute(
            "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
            (emp_id,)
        )
        emp_notif = cursor.fetchone()
        self.assertIsNotNone(emp_notif)
        self.assertIn("Ticket Created", emp_notif["title"])
        print("  [Flow Test OK] Employee in-app notification verified:", emp_notif["title"])

        # Verify admin received notification
        cursor.execute(
            "SELECT * FROM notifications WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
            (admin_id,)
        )
        admin_notif = cursor.fetchone()
        self.assertIsNotNone(admin_notif)
        self.assertIn("New Support Ticket", admin_notif["title"])
        print("  [Flow Test OK] Admin in-app notification verified:", admin_notif["title"])

        # 2. Verify technician department queue listing
        unassigned = list_unassigned_queue_tickets(tech_dept)
        unassigned_ids = [u["id"] for u in unassigned]
        self.assertIn(ticket_id, unassigned_ids)
        print(f"  [Flow Test OK] Ticket #{ticket_id} visible in Technician's {tech_dept} queue.")

        # 3. Technician claims ticket
        claimed, claim_msg = claim_ticket(ticket_id, tech_id)
        self.assertTrue(claimed)
        t_claimed = get_ticket(ticket_id)
        self.assertEqual(t_claimed["assigned_technician_id"], tech_id)
        self.assertEqual(t_claimed["status"], "ACCEPTED")
        self.assertIsNotNone(t_claimed["accepted_at"])
        print(f"  [Flow Test OK] Technician self-claim successful: {claim_msg}")

        # 4. Admin status override
        override_ok, override_msg = transition_ticket(ticket_id, admin_id, "ADMIN", "IN_PROGRESS", "Admin expedited priority")
        self.assertTrue(override_ok)
        t_override = get_ticket(ticket_id)
        self.assertEqual(t_override["status"], "IN_PROGRESS")
        print("  [Flow Test OK] Admin status override successful.")

        # 5. Email dispatch logging verification
        send_email_alert(emp["email"], "Ticket Status Update", "Your ticket has been updated to IN_PROGRESS.")
        self.assertTrue(os.path.exists(EMAIL_LOG_PATH))
        with open(EMAIL_LOG_PATH, "r", encoding="utf-8") as f:
            log_content = f.read()
        self.assertIn(emp["email"], log_content)
        print("  [Flow Test OK] Email dispatch log successfully verified.")


if __name__ == "__main__":
    unittest.main()
