"""Automated Test Suite for Phoenix Softech Forgot Password with Email OTP & Organization Roles.

Tests:
1. Forgot Password page rendering and Phoenix Softech branding.
2. OTP generation and dispatch to email / audit log.
3. Rejection of invalid / expired OTP codes and password validation.
4. Successful password reset via valid 6-digit OTP and subsequent login.
5. Manager and Technician affiliation (Internal vs Third-Party) verification.
"""

import os
import sys
import unittest
import hashlib
import secrets
from datetime import datetime, timedelta

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from app import app
from database.database import get_db
from utils.security import hash_password, verify_password


class TestForgotPasswordOTP(unittest.TestCase):

    def setUp(self):
        self.app = app
        self.app.config["TESTING"] = True
        self.app.config["WTF_CSRF_ENABLED"] = False
        self.client = self.app.test_client()

    def test_01_forgot_password_page_loads(self):
        """Verify the forgot password page loads with Phoenix Softech branding."""
        response = self.client.get("/auth/forgot-password")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Phoenix Softech", response.data)
        self.assertIn(b"Reset Your Password", response.data)
        self.assertIn(b"Send Verification OTP", response.data)
        print("  [OK] /auth/forgot-password page rendered with Phoenix Softech branding.")

    def test_02_forgot_password_dispatches_otp(self):
        """Verify submitting an email creates an OTP in the database and dispatches email."""
        email = "employee1@example.com"
        resp = self.client.post("/auth/forgot-password", data={
            "email": email
        }, follow_redirects=False)

        self.assertEqual(resp.status_code, 302)
        self.assertIn("/auth/reset-password", resp.headers["Location"])

        # Check DB for active token
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()
            cursor.execute(
                """
                SELECT p.id, p.token_hash, p.expires_at, p.used_at
                FROM password_reset_tokens p
                JOIN users u ON p.user_id = u.id
                WHERE u.email = %s AND p.used_at IS NULL
                ORDER BY p.id DESC LIMIT 1
                """,
                (email,)
            )
            token_row = cursor.fetchone()
            self.assertIsNotNone(token_row)
            self.assertGreater(token_row["expires_at"], datetime.now())
            cursor.close()

        # Check email dispatch log
        log_path = os.path.join(PROJECT_ROOT, "reports", "email_dispatch.log")
        self.assertTrue(os.path.exists(log_path))
        with open(log_path, "r", encoding="utf-8") as f:
            log_content = f.read()
        self.assertIn(email, log_content)
        self.assertIn("Password Reset Verification Code", log_content)
        print("  [OK] Generated and dispatched 6-digit OTP to employee email.")

    def test_03_invalid_otp_rejection(self):
        """Verify submitting an incorrect OTP fails gracefully."""
        resp = self.client.post("/auth/reset-password", data={
            "email": "employee1@example.com",
            "otp": "000000",
            "password": "NewSecret@12345",
            "confirm_password": "NewSecret@12345"
        }, follow_redirects=True)

        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Invalid or expired 6-digit verification code", resp.data)
        print("  [OK] Invalid OTP correctly rejected with security notice.")

    def test_04_successful_otp_password_reset_and_login(self):
        """Verify valid OTP resets the password and allows immediate sign-in."""
        email = "employee1@example.com"
        known_otp = f"{secrets.randbelow(900000) + 100000:06d}"
        otp_hash = hashlib.sha256(known_otp.encode("utf-8")).hexdigest()
        new_password = "ResetPassword@123"

        # Manually insert known valid OTP token for deterministic testing
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()
            cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
            user_id = cursor.fetchone()["id"]
            cursor.execute(
                "UPDATE password_reset_tokens SET used_at = CURRENT_TIMESTAMP WHERE user_id = %s",
                (user_id,)
            )
            cursor.execute(
                """
                INSERT INTO password_reset_tokens (user_id, token_hash, expires_at)
                VALUES (%s, %s, %s)
                """,
                (user_id, otp_hash, datetime.now() + timedelta(minutes=10))
            )
            db.commit()
            cursor.close()

        # Submit valid OTP and new password
        resp = self.client.post("/auth/reset-password", data={
            "email": email,
            "otp": known_otp,
            "password": new_password,
            "confirm_password": new_password
        }, follow_redirects=True)

        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Password reset successfully", resp.data)

        # Verify token is marked as used
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()
            cursor.execute(
                "SELECT used_at, password_hash FROM password_reset_tokens p JOIN users u ON p.user_id = u.id WHERE u.email = %s ORDER BY p.id DESC LIMIT 1",
                (email,)
            )
            row = cursor.fetchone()
            self.assertIsNotNone(row["used_at"])
            self.assertTrue(verify_password(row["password_hash"], new_password))
            cursor.close()

        # Test login with new password
        login_resp = self.client.post("/auth/signin", data={
            "email": email,
            "password": new_password
        }, follow_redirects=True)
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn(b"Employee Dashboard", login_resp.data)

        # Restore original password for other test suites
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()
            cursor.execute(
                "UPDATE users SET password_hash = %s WHERE email = %s",
                (hash_password("Employee@12345"), email)
            )
            db.commit()
            cursor.close()

        print("  [OK] Valid OTP reset password successfully and authenticated user.")

    def test_05_manager_and_technician_affiliations(self):
        """Verify company roles: Admin is Manager, technicians have Internal/Third-Party types."""
        with self.app.app_context():
            db = get_db()
            cursor = db.cursor()

            # Check Admin has Manager designation
            cursor.execute("SELECT full_name, role, organization FROM users WHERE role = 'ADMIN'")
            admin = cursor.fetchone()
            self.assertIn("Manager", admin["full_name"])
            self.assertEqual(admin["organization"], "Phoenix Softech")

            # Check Internal Technicians exist
            cursor.execute("SELECT id, full_name, technician_type, organization FROM users WHERE role = 'TECHNICIAN' AND technician_type = 'INTERNAL'")
            internal_techs = cursor.fetchall()
            self.assertGreater(len(internal_techs), 0)

            # Check Third-Party Technicians exist
            cursor.execute("SELECT id, full_name, technician_type, organization FROM users WHERE role = 'TECHNICIAN' AND technician_type = 'THIRD_PARTY'")
            third_party_techs = cursor.fetchall()
            self.assertGreater(len(third_party_techs), 0)
            cursor.close()

            print(f"  [OK] Phoenix Softech Manager: '{admin['full_name']}'")
            print(f"  [OK] Internal Technicians: {len(internal_techs)}, Third-Party Technicians: {len(third_party_techs)}")


if __name__ == "__main__":
    print("\n" + "=" * 80)
    print("RUNNING PHOENIX SOFTECH FORGOT PASSWORD & ORGANIZATION TESTS")
    print("=" * 80)
    unittest.main(verbosity=2)
