"""
Automated Unit & Integration Tests: Food Donation & Claiming Module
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


class DonationsTestCase(unittest.TestCase):
    def setUp(self):
        """Set up an isolated temporary database with sample donor & receiver."""
        self.db_fd, self.temp_db_path = tempfile.mkstemp(suffix=".db")
        app.config["DATABASE"] = self.temp_db_path
        app.config["TESTING"] = True
        app.config["SECRET_KEY"] = "test-secret-key"
        self.client = app.test_client()

        conn = sqlite3.connect(self.temp_db_path)
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

        hashed_pw = generate_password_hash("password123")
        # Donor 1 (id: 1)
        conn.execute("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, ("Chef Priya", "priya@kitchen.org", "+91 98888 77777", "Donor", hashed_pw))
        # NGO Receiver (id: 2)
        conn.execute("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, ("Hope NGO", "ngo@hope.org", "+91 97777 66666", "Receiver / NGO", hashed_pw))
        # Donor 2 (id: 3)
        conn.execute("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, ("Bakery Owner", "baker@sweet.org", "+91 96666 55555", "Donor", hashed_pw))

        # Seed an existing donation by Chef Priya (id: 1)
        conn.execute("""
            INSERT INTO donations (
                donor_id, food_name, quantity, food_type, pickup_location,
                expiry_date, status, contact_phone, notes
            ) VALUES (?, ?, ?, ?, ?, ?, 'Available', ?, ?)
        """, (
            1,
            "Fresh Vegetable Pulao",
            "20 Servings",
            "Cooked Meals",
            "MG Road Central Kitchen",
            "2026-11-05 18:00",
            "+91 98888 77777",
            "Hot and ready in insulated containers."
        ))

        conn.commit()
        conn.close()

    def tearDown(self):
        """Clean up the temporary database."""
        os.close(self.db_fd)
        if os.path.exists(self.temp_db_path):
            os.remove(self.temp_db_path)

    def _login_as(self, email, password="password123"):
        return self.client.post("/login", data={
            "email": email,
            "password": password
        }, follow_redirects=True)

    def test_tc07_valid_food_donation(self):
        """TC-07: Logged-in donor can post valid surplus food donation."""
        self._login_as("priya@kitchen.org")

        response = self.client.post("/donate", data={
            "food_name": "Paneer Butter Masala & Rotis",
            "quantity": "35 Portions",
            "food_type": "Cooked Meals",
            "pickup_location": "Brigade Road, Bengaluru",
            "expiry_date": "2026-11-04T21:00",
            "contact_phone": "+91 98888 77777",
            "notes": "Vegetarian meal prepared for private banquet."
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Successfully posted donation", response.data)

        # Verify entry in database
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT food_name, quantity, status FROM donations WHERE food_name LIKE '%Paneer%'")
        row = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(row)
        self.assertEqual(row[0], "Paneer Butter Masala & Rotis")
        self.assertEqual(row[1], "35 Portions")
        self.assertEqual(row[2], "Available")

    def test_tc08_empty_donation_fields(self):
        """TC-08: Submitting empty required donation fields should fail validation."""
        self._login_as("priya@kitchen.org")

        response = self.client.post("/donate", data={
            "food_name": "",
            "quantity": "",
            "food_type": "Cooked Meals",
            "pickup_location": "",
            "expiry_date": "",
            "notes": ""
        }, follow_redirects=True)

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Please complete all required fields", response.data)

    def test_claim_food_success(self):
        """An NGO receiver can claim an available food listing."""
        self._login_as("ngo@hope.org")

        # Get the ID of the seeded donation
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM donations WHERE food_name = 'Fresh Vegetable Pulao'")
        donation_id = cursor.fetchone()[0]
        conn.close()

        # Claim the donation
        response = self.client.post(f"/claim-food/{donation_id}", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Successfully claimed", response.data)

        # Check status is updated to Claimed in DB
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM donations WHERE id = ?", (donation_id,))
        updated_status = cursor.fetchone()[0]
        conn.close()

        self.assertEqual(updated_status, "Claimed")

    def test_tc12_delete_own_donation_success(self):
        """TC-12: The owner of a donation listing can delete it successfully."""
        self._login_as("priya@kitchen.org")

        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM donations WHERE donor_id = 1 LIMIT 1")
        donation_id = cursor.fetchone()[0]
        conn.close()

        response = self.client.post(f"/delete-donation/{donation_id}", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"has been deleted", response.data)

        # Verify record is gone from DB
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM donations WHERE id = ?", (donation_id,))
        count = cursor.fetchone()[0]
        conn.close()

        self.assertEqual(count, 0)

    def test_delete_other_user_donation_fails(self):
        """A user cannot delete another donor's food listing."""
        # Log in as baker (id: 3), try to delete Priya's donation (id: 1, donor_id: 1)
        self._login_as("baker@sweet.org")

        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM donations WHERE donor_id = 1 LIMIT 1")
        donation_id = cursor.fetchone()[0]
        conn.close()

        response = self.client.post(f"/delete-donation/{donation_id}", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Unauthorized", response.data)

        # Verify record was NOT deleted
        conn = sqlite3.connect(self.temp_db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM donations WHERE id = ?", (donation_id,))
        count = cursor.fetchone()[0]
        conn.close()

        self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
