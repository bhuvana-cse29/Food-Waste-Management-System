# System Design Documentation
## FoodShare – Food Waste Management System
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Architectural Overview

FoodShare adopts a modern **3-Tier Model-View-Controller (MVC)** architectural pattern, separating data models, presentation templates, and application routing logic into distinct, loosely-coupled layers.

```mermaid
flowchart TD
    subgraph ClientTier["Client Presentation Tier (Browser)"]
        UI["HTML5 / CSS3 / JavaScript Interface"]
        DOM["DOM Manipulation & Live Filters"]
        CSS["Responsive Green & White Theme"]
    end

    subgraph ControllerTier["Application / Controller Tier (Python Flask)"]
        WSGI["Flask WSGI Application (app.py)"]
        Router["URL Routing & Request Handlers"]
        AuthModule["Authentication & Session Manager"]
        DonationModule["Donation Business Logic"]
        Security["Werkzeug Password Hasher"]
        Jinja["Jinja2 Template Engine"]
    end

    subgraph DataTier["Data Persistence Tier (SQLite)"]
        DB[(SQLite3 Database: foodshare.db)]
        UsersTable["users Table"]
        DonationsTable["donations Table"]
        ClaimsTable["claims Table"]
    end

    UI -->|"HTTP GET / POST Requests"| Router
    Router --> AuthModule
    Router --> DonationModule
    AuthModule --> Security
    AuthModule -->|"SQL Queries"| DB
    DonationModule -->|"Parameterized SQL"| DB
    DB --> UsersTable
    DB --> DonationsTable
    DB --> ClaimsTable
    DonationModule -->|"Data Context"| Jinja
    Jinja -->|"Rendered HTML"| UI
```

---

### 2. Tier Decomposition

#### 2.1 Presentation Tier (View)
- **Base Layout (`templates/base.html`):** Provides global site header, navigation bar, flash notification system, and footer.
- **Views:**
  - `index.html`: Landing page with hero banner, environmental statistics, how it works, and recent community food feed.
  - `login.html` & `register.html`: Clean authentication forms with real-time feedback.
  - `dashboard.html`: Authenticated user management hub with metric cards and donation listings.
  - `donate.html`: Working multi-attribute surplus food listing form.
  - `find_food.html`: Interactive search and category filtering interface.
  - `test_cases.html`: Academic lab verification matrix.

#### 2.2 Application Controller Tier (Controller)
Implemented in `app.py`:
- **Session Management:** Uses cryptographically signed HTTP cookies storing active user session identity.
- **Access Control:** Implements the `@login_required` Python decorator to protect private endpoints.
- **Data Validation Layer:** Validates email regex, string lengths, date formats, and foreign key relationships before executing persistence logic.

#### 2.3 Data Storage Tier (Model)
Implemented via SQLite 3 relational database (`database/foodshare.db`):
- Relational schema enforced with foreign key constraints (`PRAGMA foreign_keys = ON;`).
- Parameterized SQL statements preventing SQL Injection attacks.
- Automatic initialization and sample data seeding via `database/init_db.py`.

---

### 3. Component Interaction Workflow

```mermaid
sequenceDiagram
    autonumber
    actor Donor as Food Donor
    participant Browser as Client Browser
    participant Flask as Flask Server (app.py)
    participant SQLite as SQLite Database

    Donor->>Browser: Fill Surplus Food Form (Item, Qty, Expiry, Location)
    Donor->>Browser: Click "Publish Food Donation"
    Browser->>Flask: POST /donate (Payload + Session Cookie)
    Flask->>Flask: Verify Session & Validate Input
    Flask->>SQLite: INSERT INTO donations (donor_id, food_name, quantity, ...)
    SQLite-->>Flask: Query Confirmation (id: X)
    Flask->>Flask: Set Flash Alert "Successfully posted donation"
    Flask-->>Browser: HTTP 302 Redirect to /find-food
    Browser->>Flask: GET /find-food
    Flask->>SQLite: SELECT * FROM donations JOIN users ORDER BY created_at DESC
    SQLite-->>Flask: Return updated donation list
    Flask-->>Browser: Render updated find_food.html
```

---

### 4. Security Architecture

1. **Password Hashing:**
   Passwords are never stored in plaintext. FoodShare uses `werkzeug.security.generate_password_hash` which generates a salted PBKDF2-HMAC-SHA256 digest:
   $$\text{Hash} = \text{PBKDF2}(\text{password}, \text{salt}, \text{iterations}=600000)$$
2. **SQL Injection Prevention:**
   All database queries use parameterized placeholders (`?`), completely isolating user input strings from SQL commands:
   ```python
   cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
   ```
3. **Session Security:**
   Server-side sessions are signed using a secret cryptographic key, preventing client session tampering.
4. **Authorization Checks:**
   Deletion requests verify that the `session['user_id']` strictly matches the `donor_id` of the target donation record before deleting.
