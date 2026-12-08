# Database Design Documentation
## FoodShare – Food Waste Management System
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Entity-Relationship (ER) Diagram

The database structure consists of three normalized entities: **Users**, **Donations**, and **Claims**, linked by referential integrity foreign keys.

```mermaid
erDiagram
    USERS ||--o{ DONATIONS : "lists / creates"
    USERS ||--o{ CLAIMS : "initiates"
    DONATIONS ||--o{ CLAIMS : "receives"

    USERS {
        INTEGER id PK "Auto Increment"
        TEXT name "Full Name or Org Name"
        TEXT email UK "Unique Email Address"
        TEXT phone "Contact Number"
        TEXT user_type "Donor, Receiver / NGO, Volunteer"
        TEXT password_hash "Salted Cryptographic Hash"
        TIMESTAMP created_at "Registration Timestamp"
    }

    DONATIONS {
        INTEGER id PK "Auto Increment"
        INTEGER donor_id FK "References USERS(id)"
        TEXT food_name "Name of Food Item"
        TEXT quantity "Quantity / Portion Count"
        TEXT food_type "Cooked, Raw, Bakery, etc."
        TEXT pickup_location "Collection Address"
        TEXT expiry_date "Safe Expiry Deadline"
        TEXT status "Available, Claimed, Completed"
        TEXT contact_phone "Pickup Contact"
        TEXT notes "Handling & Dietary Instructions"
        TIMESTAMP created_at "Listing Timestamp"
    }

    CLAIMS {
        INTEGER id PK "Auto Increment"
        INTEGER donation_id FK "References DONATIONS(id)"
        INTEGER claimer_id FK "References USERS(id)"
        TEXT status "Claimed, Collected, Cancelled"
        TEXT message "Coordination Notes"
        TIMESTAMP claimed_at "Claim Timestamp"
    }
```

---

### 2. Relational Schema & Data Dictionary

#### 2.1 `users` Table
Stores registered donors, NGOs, and volunteers.

| Column | Data Type | Nullable | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | NO | `AUTOINCREMENT` | Primary Key. |
| `name` | `TEXT` | NO | None | User's full name or business organization. |
| `email` | `TEXT` | NO | None | Unique user email (enforced with Unique Index). |
| `phone` | `TEXT` | YES | None | Primary telephone contact. |
| `user_type`| `TEXT` | NO | `'Donor'` | Role: `'Donor'`, `'Receiver / NGO'`, `'Volunteer'`. |
| `password_hash`| `TEXT` | NO | None | PBKDF2:SHA256 salted password digest. |
| `created_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Account creation timestamp. |

#### 2.2 `donations` Table
Stores surplus food listings with logistical and shelf-life attributes.

| Column | Data Type | Nullable | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | NO | `AUTOINCREMENT` | Primary Key. |
| `donor_id` | `INTEGER` | NO | None | Foreign Key referencing `users(id)` with `ON DELETE CASCADE`. |
| `food_name` | `TEXT` | NO | None | Name and description of food item. |
| `quantity` | `TEXT` | NO | None | Quantity / portions (e.g., `"25 Meals"`, `"10 kg"`). |
| `food_type` | `TEXT` | NO | None | Category (Cooked Meals, Bakery, Produce, etc.). |
| `pickup_location`| `TEXT` | NO | None | Physical address for food pickup. |
| `expiry_date`| `TEXT` | NO | None | Date & time indicating consumption limit. |
| `status` | `TEXT` | NO | `'Available'` | Status: `'Available'`, `'Claimed'`, `'Completed'`. |
| `contact_phone`| `TEXT` | YES | None | Direct telephone for pickup coordinator. |
| `notes` | `TEXT` | YES | None | Storage, vegetarian/vegan, allergy notices. |
| `created_at`| `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Time listing was published. |

#### 2.3 `claims` Table
Logs claim transactions initiated by NGOs or community receivers.

| Column | Data Type | Nullable | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | NO | `AUTOINCREMENT` | Primary Key. |
| `donation_id`| `INTEGER` | NO | None | Foreign Key referencing `donations(id)`. |
| `claimer_id` | `INTEGER` | NO | None | Foreign Key referencing `users(id)`. |
| `status` | `TEXT` | NO | `'Claimed'` | Lifecycle status of the claim. |
| `message` | `TEXT` | YES | None | Pickup coordination message. |
| `claimed_at` | `TIMESTAMP` | NO | `CURRENT_TIMESTAMP` | Timestamp of claim action. |

---

### 3. Normalization Analysis

#### 3.1 First Normal Form (1NF)
- **Criterion:** All table attributes contain atomic, indivisible values; no repeating groups exist.
- **Verification:** Every field (`food_name`, `quantity`, `pickup_location`, etc.) holds a single scalar value. Each table defines a clear primary key (`id`).

#### 3.2 Second Normal Form (2NF)
- **Criterion:** The schema is in 1NF and all non-key attributes are fully functionally dependent on the entire primary key (no partial dependencies).
- **Verification:** Because every table uses a single-column surrogate primary key (`id`), no partial dependencies on a composite key can exist. All attributes depend strictly on `id`.

#### 3.3 Third Normal Form (3NF)
- **Criterion:** The schema is in 2NF and no transitive dependencies exist (non-key attributes depend only on the primary key, not on other non-key attributes).
- **Verification:** In `donations`, donor details such as donor name, donor email, and donor role are not duplicated; instead, only the foreign key `donor_id` is stored. To display donor information, a relational SQL `JOIN` is executed dynamically, eliminating update anomalies and data redundancy.

---

### 4. Integrity Constraints & Performance Indexing

1. **Foreign Key Enforcement:**
   Executed upon connection establishment:
   ```sql
   PRAGMA foreign_keys = ON;
   ```
2. **Indexing:**
   To guarantee rapid query response times during high-frequency searches and joins, dedicated indexes are created:
   ```sql
   CREATE INDEX IF NOT EXISTS idx_donations_status ON donations(status);
   CREATE INDEX IF NOT EXISTS idx_donations_donor ON donations(donor_id);
   CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
   ```
