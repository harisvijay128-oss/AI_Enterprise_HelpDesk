import os
import sys

# Add project root to Python path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

from flask import Flask
from config import Config
from database.database import mysql
from utils.security import hash_password


app = Flask(__name__)
app.config.from_object(Config)

mysql.init_app(app)


def create_admin():
    email = Config.ADMIN_EMAIL
    password = Config.ADMIN_PASSWORD
    full_name = "Phoenix Softech Manager (Admin)"
    organization = "Phoenix Softech"

    with app.app_context():
        cursor = mysql.connection.cursor()

        cursor.execute(
            "SELECT id FROM users WHERE email = %s",
            (email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:
            print(f"Admin already exists: {email}")
            cursor.close()
            return

        password_hash = hash_password(password)

        cursor.execute(
            """
            INSERT INTO users
            (
                full_name,
                email,
                password_hash,
                role,
                status,
                email_verified,
                organization
            )
            VALUES (%s, %s, %s, 'ADMIN', 'ACTIVE', TRUE, %s)
            """,
            (
                full_name,
                email,
                password_hash,
                organization
            )
        )

        mysql.connection.commit()
        cursor.close()

        print("Admin account created successfully!")
        print(f"Email: {email}")
        print(f"Password: {password}")


if __name__ == "__main__":
    create_admin()