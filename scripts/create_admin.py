"""
Create or update an admin account securely via CLI.
Usage:
    python scripts/create_admin.py
"""
import getpass
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from database.repository import create_admin_user, get_admin_by_username
from utils.validators import is_valid_email


def main() -> None:
    app = create_app()
    with app.app_context():
        username = input("Admin username: ").strip()
        if len(username) < 3:
            print("Error: Username must be at least 3 characters.")
            sys.exit(1)
        if get_admin_by_username(username):
            print(f"Error: Admin '{username}' already exists.")
            sys.exit(1)

        email = input("Admin email: ").strip()
        if not is_valid_email(email):
            print("Error: Enter a valid email address.")
            sys.exit(1)

        password = getpass.getpass("Admin password (min 8 chars): ")
        if len(password) < 8:
            print("Error: Password must be at least 8 characters.")
            sys.exit(1)

        confirm = getpass.getpass("Confirm password: ")
        if password != confirm:
            print("Error: Passwords do not match.")
            sys.exit(1)

        create_admin_user(username, email, password)
        print(f"Admin account '{username}' created successfully.")


if __name__ == "__main__":
    main()
