"""
Automated Route & Security Access Tests
Tests HTTP status codes, template rendering, and access control.
"""

import os
import sys
import unittest
import tempfile
import sqlite3

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import app
from database.init_db import SCHEMA_PATH


class RoutesTestCase(unittest.TestCase):
    def setUp(self):
        self.db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        app.config["DATABASE"] = self.temp_db_path
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test-secret-key"
        self.client = app.test_client()

        conn = sqlite3.connect(self.temp_db_path)
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        conn.close()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def test_home_page_status(self):
        """Home page should return HTTP 200 OK and render brand elements."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"FoodShare", response.data)
        self.assertIn(b"Save Food, Share Hope", response.data)

    def test_find_food_page_status(self):
        """Find Food page should return HTTP 200 OK."""
        response = self.client.get("/find-food")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Available Surplus Food", response.data)

    def test_test_cases_page_status(self):
        """Test Cases page should return HTTP 200 OK and render test table."""
        response = self.client.get("/test-cases")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"System Verification & Test Cases", response.data)
        self.assertIn(b"TC-01", response.data)

    def test_dashboard_unauthenticated_redirects(self):
        """Dashboard access by guest must redirect to /login with 302."""
        response = self.client.get("/dashboard", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_donate_unauthenticated_redirects(self):
        """Donate access by guest must redirect to /login with 302."""
        response = self.client.get("/donate", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

    def test_404_page(self):
        """Non-existent route should return HTTP 404."""
        response = self.client.get("/non-existent-page-xyz")
        self.assertEqual(response.status_code, 404)
        self.assertIn(b"Page Not Found", response.data)


if __name__ == "__main__":
    unittest.main()
