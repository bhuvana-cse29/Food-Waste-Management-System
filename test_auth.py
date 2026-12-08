"""
Automated Unit & Integration Tests: User Authentication Module
Uses Python standard library unittest.
"""

import os
import sys
import unittest
import tempfile
import sqlite3

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database.init_db import SCHEMA_PATH
from werkzeug.security import generate_password_hash


class AuthTestCase(unittest.TestCase):
    def setUp(self):
        """Set up an isolated temporary database for testing."""
        self.db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        app.config["DATABASE"] = self.temp_db_path
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test-secret-key"
        self.client = app.test_client()

        # Initialize schema and a test user
        conn = sqlite3.connect(self.temp_db_path)
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

        # Seed one test donor
        hashed_pw = generate_password_hash("password123")
        conn.execute("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, ("Test Donor", "donor@test.org", "+91 99999 88888", "Donor", hashed_pw))
        conn.commit()
        conn.close()

    def tearDown(self):
        """Clean up the temporary database."""
        os.close(self.db_fd)
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_tc01_valid_login(self):
        """TC-01: Valid user login should succeed and redirect to dashboard."""
        response = self.client.post("/login", data={
            "email": "donor@test.org",
            "password": "password123"
        }, follow_redirects=False)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/dashboard", response.headers["Location"])

        # Check session after redirect
        with self.client.session_transaction() as sess:
            self.assertEqual(sess["user_email"], "donor@test.org")
            self.assertEqual(sess["user_name"], "Test Donor")

    def test_tc02_invalid_login_wrong_password(self):
        """TC-02: Login with incorrect password should fail with error message."""
        response = self.client.post("/login", data={
            "email": "donor@test.org",
            "password": "wrongpassword"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Invalid email or password", response.data)

    def test_tc03_empty_login_fields(self):
        """TC-03: Submitting empty login credentials should display validation error."""
        response = self.client.post("/login", data={
            "email": "",
            "password": ""
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please enter both email and password", response.data)

    def test_tc04_successful_registration(self):
        """TC-04: Valid registration should insert new user and redirect to login."""
        response = self.client.post("/register", data={
            "name": "New Volunteer",
            "email": "volunteer@test.org",
            "phone": "+91 91234 56789",
            "user_type": "Volunteer",
            "password": "mypassword123",
            "confirm_password": "mypassword123"
        }, follow_redirects=False)

        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

        # Verify user exists in SQLite
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT name, user_type FROM users WHERE email = 'volunteer@test.org'")
        row = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(row)
        self.assertEqual(row[0], "New Volunteer")
        self.assertEqual(row[1], "Volunteer")

    def test_tc05_duplicate_email_registration(self):
        """TC-05: Registration with already existing email should be rejected."""
        response = self.client.post("/register", data={
            "name": "Duplicate User",
            "email": "donor@test.org",  # already exists in DB
            "phone": "+91 99999 00000",
            "user_type": "Donor",
            "password": "password123",
            "confirm_password": "password123"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"already exists", response.data)

    def test_tc06_password_mismatch_registration(self):
        """TC-06: Registration with non-matching passwords should be rejected."""
        response = self.client.post("/register", data={
            "name": "Mismatch User",
            "email": "mismatch@test.org",
            "phone": "+91 99999 11111",
            "user_type": "Donor",
            "password": "password123",
            "confirm_password": "differentpassword"
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Passwords do not match", response.data)

    def test_tc10_logout_functionality(self):
        """TC-10: Logging out should clear session and redirect to login."""
        # Log in first
        self.client.post("/login", data={
            "email": "donor@test.org",
            "password": "password123"
        })

        # Now logout
        response = self.client.get("/logout", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

        # Verify session is cleared
        with self.client.session_transaction() as sess:
            self.assertNotIn("user_id", sess)


if __name__ == "__main__":
    unittest.main()
