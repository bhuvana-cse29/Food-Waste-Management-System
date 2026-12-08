# FoodShare – Food Waste Management System
> **B.Tech Software Engineering Lab Project**  
> **Tagline:** *"Save Food, Share Hope"*  
> **Tech Stack:** Python Flask • SQLite3 • HTML5 • CSS3 • JavaScript (ES6)

---

## 📖 Project Overview
**FoodShare** is a full-stack, responsive web application engineered to solve the twin challenges of urban food waste and hunger. It provides a real-time digital bridge connecting commercial food businesses (restaurants, catering halls, supermarkets, bakeries) and individuals with verified NGOs, youth shelters, orphanages, and community food banks.

---

## 🌟 Key Features

1. **Home Page (`/`):**
   - Modern green & white eco-friendly theme with crisp brand SVG graphics.
   - Tagline: *"Save Food, Share Hope"*.
   - Educational overview of food waste management and ecological impact (greenhouse gas mitigation, water conservation).
   - 3-step visual workflow (*List &rarr; Browse & Claim &rarr; Pickup & Nourish*).
   - Live metrics banner, quick action buttons (*"Donate Food"*, *"Find Food"*), and academic contact footer.

2. **User Authentication Module (`/login`, `/register`):**
   - Role-based registration (*Food Donor*, *Receiver / NGO*, *Community Volunteer*).
   - Complete input validation (email format regex, minimum 6 characters, password confirmation matching).
   - Secure one-way cryptographic password hashing using Werkzeug (PBKDF2-HMAC-SHA256).
   - Flash alert messages for invalid credentials, duplicate email detection, and session security.
   - Clean logout functionality with session destruction.

3. **Dashboard Module (`/dashboard`):**
   - Protected with custom `@login_required` authentication gate.
   - Real-time metric cards: *Your Active Listings*, *Available Community Meals*, *Total Rescued / Claimed*, and *Total System Donations*.
   - Management table for the user's own donations with delete authorization and status indicators.
   - Live community feed of surplus food listings with instant claiming capability.

4. **Food Donation Module (`/donate`):**
   - Working food donation form capturing:
     - Food Item Name
     - Quantity / Portion count
     - Food Category (*Cooked Meals*, *Raw Groceries*, *Bakery Items*, *Fruits & Vegetables*, *Packaged & Canned*, *Dairy Products*)
     - Pickup Location address
     - Expiry Date & Time (with minimum datetime constraint)
     - Coordinator Phone Number
     - Dietary & Handling Notes
   - Persists data to SQLite and updates the community feed immediately.

5. **Find Surplus Food Module (`/find-food`):**
   - Publicly accessible surplus food board.
   - Search bar and category filters with instant live JavaScript filtering as well as server-side queries.
   - Food cards displaying freshness badges, portion counts, pickup location, expiry countdown, and claim action.

6. **Software Engineering Test Cases Page (`/test-cases`):**
   - Interactive academic test matrix covering 12 formal test scenarios with ID, Scenario, Input, Expected Result, Actual Result, and Status (*Pass*).
   - Test execution metrics (12/12 Passed, 100% Pass Rate).

7. **Automated Testing Suite (`tests/`):**
   - 18 automated unit and integration tests using Python's built-in `unittest` framework.
   - Tests authentication, session handling, validation rules, donation creation, claiming, and deletion permissions.

8. **Software Engineering Documentation (`documentation/`):**
   - `SRS.md`: IEEE 830 standard Software Requirements Specification.
   - `SYSTEM_DESIGN.md`: High & Low-level MVC system architecture with Mermaid diagrams.
   - `USE_CASE_DIAGRAM.md`: Use case diagram and detailed specifications (UC-01 to UC-08).
   - `DATA_FLOW_DIAGRAM.md`: DFD Level 0, Level 1, and Level 2 diagrams with data dictionary.
   - `DATABASE_DESIGN.md`: ER diagram, relational schema, data dictionary, and 3NF normalization.
   - `TESTING_DOCUMENTATION.md`: Unit, Integration, Black-Box, White-Box testing, and Traceability Matrix.

---

## 🗂️ Project Directory Structure

```text
Food/
├── app.py                      # Main Flask application and URL routing
├── requirements.txt            # Python dependencies (Flask, Werkzeug)
├── README.md                   # Setup guide and documentation
│
├── database/
│   ├── schema.sql              # SQLite database schema (Users, Donations, Claims)
│   ├── init_db.py              # Script to create and seed database with sample data
│   └── foodshare.db            # Auto-generated SQLite database
│
├── static/
│   ├── css/
│   │   ├── style.css           # Global modern green & white stylesheet
│   │   └── dashboard.css       # Dedicated dashboard stylesheet
│   ├── js/
│   │   ├── main.js             # Client-side validation, live search, mobile menu
│   │   └── dashboard.js        # Dashboard actions, modals, delete confirmation
│   └── images/
│       ├── logo.svg            # Brand logo mark with leaf and bowl motif
│       ├── hero-illustration.svg # Hero section vector illustration
│       ├── how-it-works-donate.svg
│       ├── how-it-works-verify.svg
│       ├── how-it-works-deliver.svg
│       └── impact-eco.svg      # Environmental impact illustration
│
├── templates/
│   ├── base.html               # Master layout template (Navbar, Flash, Footer)
│   ├── index.html              # Home page with hero, stats, and workflows
│   ├── login.html              # User login page
│   ├── register.html           # User registration page
│   ├── dashboard.html          # User dashboard with management tables
│   ├── donate.html             # Surplus food donation form
│   ├── find_food.html          # Available surplus food search & filter page
│   ├── test_cases.html         # SE Lab 12 formal test cases page
│   └── 404.html                # Friendly 404 error page
│
├── tests/
│   ├── __init__.py
│   ├── test_auth.py            # Authentication unit tests
│   ├── test_donations.py       # Food donation & claiming unit tests
│   ├── test_routes.py          # HTTP routes and access control tests
│   └── run_tests.py            # Unified automated test runner
│
└── documentation/
    ├── SRS.md                  # Software Requirements Specification (IEEE 830)
    ├── SYSTEM_DESIGN.md        # System architecture and MVC design
    ├── USE_CASE_DIAGRAM.md     # Use case diagram & specifications
    ├── DATA_FLOW_DIAGRAM.md    # DFD Level 0, Level 1, Level 2
    ├── DATABASE_DESIGN.md      # ER diagram & 3NF database normalization
    └── TESTING_DOCUMENTATION.md # Unit, Integration, Black-Box & White-Box testing
```

---

## 🚀 How to Run the Project in Visual Studio Code

Follow these simple, beginner-friendly steps to run the application locally:

### Step 1: Open the Project in VS Code
1. Launch **Visual Studio Code**.
2. Click **File** &rarr; **Open Folder...** (or press `Ctrl + K, Ctrl + O`).
3. Select this folder: `c:\Users\BHUVANA\OneDrive\Desktop\Food`.

### Step 2: Open the Integrated Terminal
- Press ``Ctrl + ` `` (Backtick) or click **Terminal** &rarr; **New Terminal** in the top menu.
- A PowerShell or Command Prompt terminal will appear at the bottom.

### Step 3: Install Required Dependencies
In the terminal, run the following command:
```bash
py -m pip install -r requirements.txt
```
*(If your system uses `python` instead of `py`, run: `python -m pip install -r requirements.txt`)*

### Step 4: Run the Application
Start the Flask server by running:
```bash
py app.py
```
*(or `python app.py`)*

You will see output in the terminal:
```text
============================================================
  FoodShare – Food Waste Management System
  Running locally on http://127.0.0.1:5000
  Press CTRL+C in VS Code terminal to stop the server.
============================================================
 * Running on http://127.0.0.1:5000
```

### Step 5: Open in Your Web Browser
- Hold `Ctrl` and click the link: **`http://127.0.0.1:5000`**  
- Or open your browser (Chrome, Edge, Firefox) and type: `http://localhost:5000`

---

## 🔑 Demo Login Accounts (For Lab Evaluation)

The application comes pre-loaded with sample users and realistic food donation listings so you can demonstrate all features immediately:

| Role | Email Address | Password | Name / Organization |
| :--- | :--- | :--- | :--- |
| **Food Donor** | `donor@foodshare.org` | `password123` | Green Leaf Bistro (Ananya) |
| **NGO / Receiver** | `ngo@foodshare.org` | `password123` | Hope Foundation NGO (Rahul) |
| **Donor (Baker)** | `bakery@foodshare.org` | `password123` | Sunrise Bakery (Chef Vikram) |
| **Community Donor** | `bhuwana@foodshare.org` | `password123` | Bhuvana K. |

*You can also create a new account at any time via the **Register** page.*

---

## 🧪 How to Run Automated Unit Tests

In your VS Code terminal, run the unified test runner:
```bash
py tests/run_tests.py
```
*(or `python tests/run_tests.py`)*

This runs all **18 automated tests** spanning authentication, donation CRUD, security access gates, and routing:
```text
  Total Tests Executed : 18
  Passed Tests         : 18 [PASS]
  Failed Tests         : 0
  Errored Tests        : 0

  >>> STATUS: ALL TESTS PASSED SUCCESSFULLY! (100% Pass Rate) <<<
```

---

## 📋 Software Engineering Lab Evaluation Checklist

| Requirement | Implementation Detail | Location | Status |
| :--- | :--- | :--- | :---: |
| **Home Page** | Logo, tagline, food waste info, eco impact, workflow, buttons | `templates/index.html` | ✅ Complete |
| **User Authentication** | Registration, login, validation, hash, session, logout | `templates/login.html`, `templates/register.html` | ✅ Complete |
| **User Dashboard** | User listings, metrics, delete button, community feed | `templates/dashboard.html` | ✅ Complete |
| **Food Donation Form** | Multi-category donation form with date, quantity, location | `templates/donate.html` | ✅ Complete |
| **Find Food Page** | Filter by category, keyword search, live JS update, claim | `templates/find_food.html` | ✅ Complete |
| **Test Cases Page** | Formal IEEE table with 12 test cases (10 required + 2 extra) | `templates/test_cases.html` | ✅ Complete |
| **Automated Testing** | 18 unittests with test runner | `tests/` | ✅ Complete |
| **SE Documentation** | SRS, System Design, Use Cases, DFDs, ER & 3NF, Testing Docs | `documentation/` | ✅ Complete |
| **Clean UI Theme** | Modern green & white sustainable theme, custom SVGs | `static/css/`, `static/images/` | ✅ Complete |
| **Sample Data** | Pre-seeded with 4 accounts and realistic food listings | `database/init_db.py` | ✅ Complete |

---

## 🛡️ License & Academic Notice
This project is developed for academic demonstration in the **B.Tech Software Engineering Lab**. It is open for educational use and extension.
