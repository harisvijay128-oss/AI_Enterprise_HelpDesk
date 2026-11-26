import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database.database import get_db
from utils.security import validate_password_strength, check_login_rate_limit, record_failed_login, reset_login_attempts
from utils.csrf import generate_csrf_token, CSRF_SESSION_KEY
from services.ticket_service import create_ticket


class TestSecurityFeatures(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["CSRF_ENABLED_IN_TESTS"] = True
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()

    def tearDown(self):
        self.app.config["CSRF_ENABLED_IN_TESTS"] = False
        self.ctx.pop()

    def test_security_headers(self):
        """Verify OWASP defensive headers applied on HTTP responses."""
        resp = self.client.get("/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.headers.get("X-Content-Type-Options"), "nosniff")
        self.assertEqual(resp.headers.get("X-Frame-Options"), "SAMEORIGIN")
        self.assertEqual(resp.headers.get("X-XSS-Protection"), "1; mode=block")
        self.assertIn("Content-Security-Policy", resp.headers)
        self.assertEqual(resp.headers.get("Referrer-Policy"), "strict-origin-when-cross-origin")
        print("  [Security Test OK] All defensive HTTP security headers present.")

    def test_csrf_protection_rejection(self):
        """Verify POST request without CSRF token is rejected with 400 Bad Request."""
        resp = self.client.post("/auth/signin", data={"email": "test@example.com", "password": "Password@123"})
        self.assertEqual(resp.status_code, 400)
        print("  [Security Test OK] State-changing POST rejected when CSRF token missing.")

    def test_csrf_protection_acceptance(self):
        """Verify POST request with valid CSRF token is accepted."""
        with self.client.session_transaction() as sess:
            sess[CSRF_SESSION_KEY] = "test-csrf-token-12345"

        resp = self.client.post(
            "/auth/signin",
            data={
                "csrf_token": "test-csrf-token-12345",
                "email": "nonexistent@example.com",
                "password": "Password@123"
            }
        )
        # Should not be 400 CSRF error (will be 200 re-render with invalid credentials message)
        self.assertNotEqual(resp.status_code, 400)
        print("  [Security Test OK] POST request with valid CSRF token successfully processed.")

    def test_ajax_csrf_header(self):
        """Verify AJAX/JSON POST with X-CSRFToken header is accepted."""
        with self.client.session_transaction() as sess:
            sess[CSRF_SESSION_KEY] = "ajax-token-67890"

        resp = self.client.post(
            "/employee/api/predict",
            headers={"X-CSRFToken": "ajax-token-67890"},
            json={"subject": "VPN Failure", "description": "Cannot connect to company VPN gateway."}
        )
        # Either 200 or 302/401 redirect (if not logged in), but NOT 400 CSRF failure
        self.assertNotEqual(resp.status_code, 400)
        print("  [Security Test OK] AJAX request with X-CSRFToken header accepted.")

    def test_password_policy(self):
        """Verify enterprise password strength validation rules."""
        # Too short
        ok, msg = validate_password_strength("Short1!")
        self.assertFalse(ok)

        # Missing uppercase
        ok, msg = validate_password_strength("lowercase123!")
        self.assertFalse(ok)

        # Missing digit
        ok, msg = validate_password_strength("NoDigitsHere!")
        self.assertFalse(ok)

        # Missing special char
        ok, msg = validate_password_strength("NoSpecialChar123")
        self.assertFalse(ok)

        # Valid enterprise password
        ok, msg = validate_password_strength("Enterprise@2026")
        self.assertTrue(ok)
        print("  [Security Test OK] Password policy correctly enforces complexity standards.")

    def test_brute_force_throttling(self):
        """Verify rate-limiting and temporary lockout after repeated failed attempts."""
        test_key = "127.0.0.1:attacker@example.com"
        reset_login_attempts(test_key)

        # Record 4 failed attempts (under threshold)
        for _ in range(4):
            record_failed_login(test_key)
            allowed, wait = check_login_rate_limit(test_key)
            self.assertTrue(allowed)

        # 5th failed attempt triggers lockout
        record_failed_login(test_key)
        allowed, wait = check_login_rate_limit(test_key)
        self.assertFalse(allowed)
        self.assertGreater(wait, 0)

        # Reset on success
        reset_login_attempts(test_key)
        allowed, wait = check_login_rate_limit(test_key)
        self.assertTrue(allowed)
        print(f"  [Security Test OK] Brute force throttling successfully engaged (lockout active).")

    def test_idor_protection(self):
        """Verify employee cannot access another employee's ticket."""
        db = get_db()
        cursor = db.cursor()

        # Find or create two different employees
        cursor.execute("SELECT id FROM users WHERE role = 'EMPLOYEE' AND status = 'ACTIVE' LIMIT 2")
        employees = cursor.fetchall()
        if len(employees) >= 2:
            emp1_id = employees[0]["id"]
            emp2_id = employees[1]["id"]

            # Create ticket owned by Employee 1
            ticket_id = create_ticket(
                employee_id=emp1_id,
                subject="Confidential Ticket for Employee 1",
                description="Private issue details."
            )

            # Log in as Employee 2
            with self.client.session_transaction() as sess:
                sess["user_id"] = emp2_id
                sess["role"] = "EMPLOYEE"

            # Attempt to view Employee 1's ticket
            resp = self.client.get(f"/employee/tickets/{ticket_id}")
            # Should redirect to ticket list with danger flash
            self.assertEqual(resp.status_code, 302)
            self.assertIn("/employee/tickets", resp.headers["Location"])
            print("  [Security Test OK] IDOR defense prevented Employee B from viewing Employee A's ticket.")


if __name__ == "__main__":
    unittest.main()
