"""Database migration for user profile photos and admin-approved profile update requests."""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app
from database.database import get_db


def apply_migration():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()

        # 1. Add profile_photo column to users if missing
        cursor.execute(
            """
            SELECT COUNT(*) AS cnt
            FROM information_schema.COLUMNS
            WHERE TABLE_SCHEMA = DATABASE()
              AND TABLE_NAME = 'users'
              AND COLUMN_NAME = 'profile_photo'
            """
        )
        if cursor.fetchone()["cnt"] == 0:
            cursor.execute(
                "ALTER TABLE users ADD COLUMN profile_photo VARCHAR(255) NULL AFTER phone"
            )
            print("  [OK] Added users.profile_photo column.")
        else:
            print("  [OK] users.profile_photo column already exists.")

        # 2. Create profile_update_requests table
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS profile_update_requests (
                id INT AUTO_INCREMENT PRIMARY KEY,
                user_id INT NOT NULL,
                requested_full_name VARCHAR(150) NOT NULL,
                requested_department VARCHAR(100) NULL,
                requested_phone VARCHAR(30) NULL,
                requested_organization VARCHAR(150) NULL,
                reason VARCHAR(500) NULL,
                status ENUM('PENDING', 'APPROVED', 'REJECTED') NOT NULL DEFAULT 'PENDING',
                admin_note VARCHAR(500) NULL,
                reviewed_by INT NULL,
                reviewed_at TIMESTAMP NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                CONSTRAINT fk_pur_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                CONSTRAINT fk_pur_admin FOREIGN KEY (reviewed_by) REFERENCES users(id) ON DELETE SET NULL,
                INDEX idx_pur_status (status),
                INDEX idx_pur_user (user_id)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        print("  [OK] Verified profile_update_requests table.")

        db.commit()
        cursor.close()


if __name__ == "__main__":
    apply_migration()
