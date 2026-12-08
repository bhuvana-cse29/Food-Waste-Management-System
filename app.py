"""
FoodShare – Food Waste Management System
Main Flask Web Application

Features:
- User Authentication (Registration, Secure Password Hashing, Login, Logout, Session)
- Surplus Food Donation Management (Create, List, Search/Filter, Claim, Delete)
- Responsive Green & White Sustainable UI
- Software Engineering Lab Test Cases & Metrics
"""

import os
import re
import sqlite3
from functools import wraps
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session,
    abort
)
from werkzeug.security import generate_password_hash, check_password_hash
from database.init_db import init_db, DB_PATH

# Initialize Flask application
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "foodshare-se-lab-secret-key-2026")
app.config["DATABASE"] = DB_PATH


def get_db_connection():
    """Returns a connection to the SQLite database with row factory enabled."""
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def login_required(f):
    """Decorator to protect routes that require user authentication."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user_id" not in session:
            flash("Please sign in to access this page.", "warning")
            return redirect(url_for("login", next=request.path))
        return f(*args, **kwargs)
    return decorated_function


# Ensure database is initialized on startup
if not os.path.exists(app.config["DATABASE"]):
    print("[FoodShare] Database not found. Initializing...")
    init_db()


# -------------------------------------------------------------------------
# Public Routes
# -------------------------------------------------------------------------

@app.route("/")
def index():
    """Home landing page with hero, environmental stats, workflow, and recent listings."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Total counts for statistics
    cursor.execute("SELECT COUNT(*) FROM donations")
    total_donations = cursor.fetchone()[0]

    # Fetch up to 3 recent donations with donor details
    cursor.execute("""
        SELECT d.*, u.name AS donor_name
        FROM donations d
        JOIN users u ON d.donor_id = u.id
        ORDER BY d.created_at DESC
        LIMIT 3
    """)
    recent_donations = cursor.fetchall()
    conn.close()

    return render_template(
        "index.html",
        total_donations=total_donations,
        recent_donations=recent_donations
    )


@app.route("/find-food")
def find_food():
    """Browse and filter all available surplus food donations."""
    search_query = request.args.get("q", "").strip()
    selected_type = request.args.get("type", "").strip()
    selected_status = request.args.get("status", "Available").strip()

    conn = get_db_connection()
    cursor = conn.cursor()

    # Build dynamic SQL query
    query = """
        SELECT d.*, u.name AS donor_name
        FROM donations d
        JOIN users u ON d.donor_id = u.id
        WHERE 1=1
    """
    params = []

    if selected_status and selected_status != "All":
        query += " AND d.status = ?"
        params.append(selected_status)

    if selected_type:
        query += " AND d.food_type = ?"
        params.append(selected_type)

    if search_query:
        query += """ AND (
            d.food_name LIKE ? OR 
            d.pickup_location LIKE ? OR 
            d.notes LIKE ?
        )"""
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    query += " ORDER BY d.created_at DESC"

    cursor.execute(query, params)
    donations = cursor.fetchall()
    conn.close()

    return render_template(
        "find_food.html",
        donations=donations,
        search_query=search_query,
        selected_type=selected_type,
        selected_status=selected_status
    )


@app.route("/test-cases")
def test_cases():
    """Software Engineering Lab Test Cases page with 12 formal test scenarios."""
    return render_template("test_cases.html")


# -------------------------------------------------------------------------
# User Authentication Routes
# -------------------------------------------------------------------------

@app.route("/register", methods=["GET", "POST"])
def register():
    """User registration with input validation, password confirmation, and secure hashing."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        phone = request.form.get("phone", "").strip()
        user_type = request.form.get("user_type", "Donor").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Validation 1: Required fields
        if not name or not email or not password or not confirm_password:
            flash("All required fields must be completed.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, user_type=user_type)

        # Validation 2: Email format regex
        email_regex = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        if not re.match(email_regex, email):
            flash("Please enter a valid email address.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, user_type=user_type)

        # Validation 3: Password length
        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, user_type=user_type)

        # Validation 4: Password confirmation match
        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html", name=name, email=email, phone=phone, user_type=user_type)

        conn = get_db_connection()
        cursor = conn.cursor()

        # Validation 5: Duplicate email check
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            flash("An account with this email already exists. Please sign in.", "warning")
            return render_template("register.html", name=name, email=email, phone=phone, user_type=user_type)

        # Secure password hashing with Werkzeug
        password_hash = generate_password_hash(password)

        cursor.execute("""
            INSERT INTO users (name, email, phone, user_type, password_hash)
            VALUES (?, ?, ?, ?, ?)
        """, (name, email, phone, user_type, password_hash))
        conn.commit()
        conn.close()

        flash("Account created successfully! You can now log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """User authentication and session establishment."""
    if "user_id" in session:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Validation: check non-empty
        if not email or not password:
            flash("Please enter both email and password.", "danger")
            return render_template("login.html", email=email)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        conn.close()

        # Verify password hash
        if user and check_password_hash(user["password_hash"], password):
            session.clear()
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["user_type"] = user["user_type"]
            session["user_phone"] = user["phone"]

            flash(f"Welcome back, {user['name']}!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("dashboard"))
        else:
            flash("Invalid email or password. Please try again.", "danger")
            return render_template("login.html", email=email)

    return render_template("login.html")


@app.route("/logout")
def logout():
    """Logs the user out by clearing the session."""
    session.clear()
    flash("You have been signed out successfully.", "info")
    return redirect(url_for("login"))


# -------------------------------------------------------------------------
# Protected Dashboard & Food Donation Routes
# -------------------------------------------------------------------------

@app.route("/dashboard")
@login_required
def dashboard():
    """User dashboard showing user listings, metrics, and community items."""
    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    # User's own donations
    cursor.execute("""
        SELECT * FROM donations 
        WHERE donor_id = ? 
        ORDER BY created_at DESC
    """, (user_id,))
    my_donations = cursor.fetchall()

    # Community donations
    cursor.execute("""
        SELECT d.*, u.name AS donor_name
        FROM donations d
        JOIN users u ON d.donor_id = u.id
        ORDER BY d.created_at DESC
    """)
    community_donations = cursor.fetchall()

    # System metrics
    cursor.execute("SELECT COUNT(*) FROM donations WHERE status = 'Available'")
    total_available = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM donations WHERE status = 'Claimed'")
    total_claimed = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM donations")
    total_system = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        my_donations=my_donations,
        community_donations=community_donations,
        total_available=total_available,
        total_claimed=total_claimed,
        total_system=total_system
    )


@app.route("/donate", methods=["GET", "POST"])
@login_required
def donate_food():
    """Form to submit a new surplus food donation."""
    if request.method == "POST":
        food_name = request.form.get("food_name", "").strip()
        quantity = request.form.get("quantity", "").strip()
        food_type = request.form.get("food_type", "Cooked Meals").strip()
        pickup_location = request.form.get("pickup_location", "").strip()
        expiry_date = request.form.get("expiry_date", "").strip()
        contact_phone = request.form.get("contact_phone", "").strip() or session.get("user_phone", "")
        notes = request.form.get("notes", "").strip()

        # Validation: check required fields
        if not food_name or not quantity or not pickup_location or not expiry_date:
            flash("Please complete all required fields (Food Name, Quantity, Location, Expiry).", "danger")
            return render_template(
                "donate.html",
                food_name=food_name,
                quantity=quantity,
                food_type=food_type,
                pickup_location=pickup_location,
                expiry_date=expiry_date,
                contact_phone=contact_phone,
                notes=notes
            )

        # Reformat datetime if browser provided ISO format with 'T'
        formatted_expiry = expiry_date.replace("T", " ")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO donations (
                donor_id, food_name, quantity, food_type, 
                pickup_location, expiry_date, contact_phone, notes, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Available')
        """, (
            session["user_id"],
            food_name,
            quantity,
            food_type,
            pickup_location,
            formatted_expiry,
            contact_phone,
            notes
        ))
        conn.commit()
        conn.close()

        flash(f"Successfully posted donation: '{food_name}'! Thank you for sharing hope.", "success")
        return redirect(url_for("find_food"))

    return render_template("donate.html")


@app.route("/claim-food/<int:donation_id>", methods=["POST"])
@login_required
def claim_food(donation_id):
    """Allows an NGO or community member to claim an available food listing."""
    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM donations WHERE id = ?", (donation_id,))
    donation = cursor.fetchone()

    if not donation:
        conn.close()
        flash("The requested donation was not found.", "danger")
        return redirect(url_for("find_food"))

    if donation["donor_id"] == user_id:
        conn.close()
        flash("You cannot claim your own food donation.", "warning")
        return redirect(url_for("find_food"))

    if donation["status"] != "Available":
        conn.close()
        flash("This food donation has already been claimed or completed.", "info")
        return redirect(url_for("find_food"))

    # Update donation status
    cursor.execute("UPDATE donations SET status = 'Claimed' WHERE id = ?", (donation_id,))
    
    # Record claim in claims table
    cursor.execute("""
        INSERT INTO claims (donation_id, claimer_id, status, message)
        VALUES (?, ?, 'Claimed', 'Claimed via FoodShare Web Application')
    """, (donation_id, user_id))

    conn.commit()
    conn.close()

    flash(f"Successfully claimed '{donation['food_name']}'! Please contact the donor for pickup coordination.", "success")
    return redirect(url_for("dashboard"))


@app.route("/delete-donation/<int:donation_id>", methods=["POST"])
@login_required
def delete_donation(donation_id):
    """Allows donors to delete their own food listings."""
    user_id = session["user_id"]
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM donations WHERE id = ?", (donation_id,))
    donation = cursor.fetchone()

    if not donation:
        conn.close()
        flash("Donation listing not found.", "danger")
        return redirect(url_for("dashboard"))

    # Security check: User must own the listing
    if donation["donor_id"] != user_id:
        conn.close()
        flash("Unauthorized: You can only delete your own donation listings.", "danger")
        return redirect(url_for("dashboard"))

    cursor.execute("DELETE FROM donations WHERE id = ? AND donor_id = ?", (donation_id, user_id))
    conn.commit()
    conn.close()

    flash(f"Donation listing '{donation['food_name']}' has been deleted.", "info")
    return redirect(url_for("dashboard"))


# -------------------------------------------------------------------------
# Error Handlers
# -------------------------------------------------------------------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("404.html"), 500


# Application entry point
if __name__ == "__main__":
    # Ensure database is prepared
    init_db()
    print("\n" + "=" * 60)
    print("  FoodShare – Food Waste Management System")
    print("  Running locally on http://127.0.0.1:5000")
    print("  Press CTRL+C in VS Code terminal to stop the server.")
    print("=" * 60 + "\n")
    app.run(debug=True, host="127.0.0.1", port=5000)
