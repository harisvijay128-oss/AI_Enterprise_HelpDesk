"""Execute Phoenix Softech migration on MySQL database."""

import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from flask import Flask
from config import Config
from database.database import mysql
from utils.security import hash_password

app = Flask(__name__)
app.config.from_object(Config)
mysql.init_app(app)


def apply_migration():
    with app.app_context():
        cursor = mysql.connection.cursor()
        
        # 1. Add technician_type column
        try:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN technician_type ENUM('INTERNAL', 'THIRD_PARTY') DEFAULT 'INTERNAL'
                AFTER role;
            """)
            print("[OK] Added column `technician_type` to `users`.")
        except Exception as e:
            if "Duplicate column name" in str(e) or "already exists" in str(e):
                print("[INFO] Column `technician_type` already exists.")
            else:
                print(f"[WARN] technician_type column: {e}")

        # 2. Add organization column
        try:
            cursor.execute("""
                ALTER TABLE users
                ADD COLUMN organization VARCHAR(150) DEFAULT 'Phoenix Softech'
                AFTER technician_type;
            """)
            print("[OK] Added column `organization` to `users`.")
        except Exception as e:
            if "Duplicate column name" in str(e) or "already exists" in str(e):
                print("[INFO] Column `organization` already exists.")
            else:
                print(f"[WARN] organization column: {e}")

        # 3. Update existing records
        cursor.execute("UPDATE users SET organization = 'Phoenix Softech' WHERE organization IS NULL OR organization = ''")
        cursor.execute("UPDATE users SET technician_type = 'INTERNAL' WHERE technician_type IS NULL")
        cursor.execute("UPDATE users SET full_name = 'Phoenix Softech Manager (Admin)' WHERE role = 'ADMIN'")

        # 4. Create third-party service technician if not exists
        cursor.execute("SELECT id FROM users WHERE email = 'thirdparty.alex@hardwarevendor.com'")
        if not cursor.fetchone():
            pass_hash = hash_password("Technician@12345")
            cursor.execute("""
                INSERT INTO users (
                    full_name, email, password_hash, role, technician_type,
                    organization, department, employee_id, status, email_verified
                )
                VALUES (%s, %s, %s, 'TECHNICIAN', 'THIRD_PARTY', %s, %s, %s, 'ACTIVE', 1)
            """, (
                "Alex Rivera (Third-Party Tech)",
                "thirdparty.alex@hardwarevendor.com",
                pass_hash,
                "Apex Hardware Services (Vendor)",
                "Hardware",
                "EXT-TECH-01"
            ))
            print("[OK] Inserted demo third-party service technician: thirdparty.alex@hardwarevendor.com")

        mysql.connection.commit()
        cursor.close()
        print("[SUCCESS] Phoenix Softech migration completed successfully.")


if __name__ == "__main__":
    apply_migration()
