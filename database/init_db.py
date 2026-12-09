"""
Database initialization script for FoodShare.
Sets up the SQLite database, executes schema.sql, and seeds initial sample data.
"""
import os
import sqlite3
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "foodshare.db")
SCHEMA_PATH = os.path.join(BASE_DIR, "database", "schema.sql")

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db(force_reseed=False):
    """Initializes the database schema and sample data."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db_connection()
    cursor = conn.cursor()

    # Read and execute schema
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        cursor.executescript(f.read())
    conn.commit()

    # Check if sample data already exists
    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    if user_count == 0 or force_reseed:
        print("[FoodShare] Seeding initial sample users and food donations...")
        
        # 1. Sample Users (password: password123)
        sample_password_hash = generate_password_hash("password123")
        users_data = [
            ("Green Leaf Bistro (Ananya)", "donor@foodshare.org", "+91 98765 43210", "Donor", sample_password_hash),
            ("Hope Foundation NGO (Rahul)", "ngo@foodshare.org", "+91 98111 22334", "Receiver / NGO", sample_password_hash),
            ("Bhuvana K.", "bhuwana@foodshare.org", "+91 98450 12345", "Donor", sample_password_hash),
            ("Sunrise Bakery (Chef Vikram)", "bakery@foodshare.org", "+91 99000 88776", "Donor", sample_password_hash),
        ]
        
        cursor.executemany("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, users_data)
        conn.commit()

        # Retrieve user IDs
        cursor.execute("SELECT id, email FROM users")
        user_ids = {row["email"]: row["id"] for row in cursor.fetchall()}

        # 2. Sample Food Donations
        now = datetime.now()
        exp_today = (now + timedelta(hours=6)).strftime("%Y-%m-%d %H:%M")
        exp_tomorrow = (now + timedelta(days=1, hours=4)).strftime("%Y-%m-%d %H:%M")
        exp_two_days = (now + timedelta(days=2)).strftime("%Y-%m-%d %H:%M")
        exp_three_days = (now + timedelta(days=3)).strftime("%Y-%m-%d %H:%M")

        donations_data = [
            (
                user_ids["donor@foodshare.org"],
                "Fresh Vegetable Biryani & Raita",
                "25 Servings (approx 12 kg)",
                "Cooked Meals",
                "Green Leaf Bistro, 4th Block, Koramangala, Bengaluru",
                exp_today,
                "Available",
                "+91 98765 43210",
                "Packed hot in food-grade aluminum containers. Prepared for a corporate buffet at 1:00 PM."
            ),
            (
                user_ids["bakery@foodshare.org"],
                "Whole Wheat Bread Loaves & Muffins",
                "30 Bread Loaves + 45 Banana Muffins",
                "Bakery Items",
                "Sunrise Bakery, Indiranagar 100ft Road, Bengaluru",
                exp_tomorrow,
                "Available",
                "+91 99000 88776",
                "Freshly baked early this morning. Unsold retail inventory, fully sealed and hygienic."
            ),
            (
                user_ids["bhuwana@foodshare.org"],
                "Fresh Farm Apples & Seasonal Oranges",
                "15 kg crates",
                "Fruits & Vegetables",
                "Community Center Hub, Jayanagar 7th Block",
                exp_two_days,
                "Available",
                "+91 98450 12345",
                "Excess harvest from organic farm collective. Crisp, fresh, and ready for immediate distribution."
            ),
            (
                user_ids["donor@foodshare.org"],
                "Steamed Basmati Rice & Mixed Dal Curry",
                "40 Servings",
                "Cooked Meals",
                "Green Leaf Bistro, Banquet Hall Entrance",
                exp_today,
                "Claimed",
                "+91 98765 43210",
                "Reserved by Hope Foundation NGO. Scheduled for pickup at 5:30 PM."
            ),
            (
                user_ids["bakery@foodshare.org"],
                "Packaged Oats & Dry Pulses (Toor Dal, Moong)",
                "20 kg (10 packets x 2kg)",
                "Packaged & Canned",
                "Sunrise Central Storehouse, MG Road",
                exp_three_days,
                "Available",
                "+91 99000 88776",
                "Long shelf life intact. Ideal for community shelter pantry."
            ),
        ]

        cursor.executemany("""
            INSERT INTO donations (
                donor_id, food_name, quantity, food_type, pickup_location,
                expiry_date, status, contact_phone, notes
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, donations_data)
        conn.commit()

        # 3. Sample claim for the Claimed item
        cursor.execute("SELECT id FROM donations WHERE status = 'Claimed' LIMIT 1")
        claimed_row = cursor.fetchone()
        if claimed_row:
            cursor.execute("""
                INSERT INTO claims (donation_id, claimer_id, status, message)
                VALUES (?, ?, 'Claimed', 'Collecting for evening meal distribution at youth shelter.')
            """, (claimed_row["id"], user_ids["ngo@foodshare.org"]))
            conn.commit()

        print("[FoodShare] Database initialized and seeded successfully.")
    else:
        print(f"[FoodShare] Database already exists with {user_count} users. Ready.")

    conn.close()

if __name__ == "__main__":
    init_db()
