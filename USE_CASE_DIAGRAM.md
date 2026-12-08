# Use Case Documentation
## FoodShare – Food Waste Management System
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Actor Definitions

| Actor | Classification | Description |
| :--- | :--- | :--- |
| **Food Donor** | Primary Human Actor | Restaurants, catering businesses, bakeries, or individuals with surplus edible food to list. |
| **Food Receiver / NGO** | Primary Human Actor | Community shelters, orphanages, non-profit organizations, and food banks seeking food supplies. |
| **Community Volunteer** | Secondary Actor | Coordinates pickup and delivery of claimed food listings. |
| **Guest / Visitor** | Human Actor | Unregistered user browsing public food availability and environmental education resources. |
| **System Database** | Secondary Automated Actor | Stores user accounts, donations, claims, and audit timestamps. |

---

### 2. Use Case Diagram

```mermaid
flowchart LR
    Donor(("👤 Food Donor"))
    Receiver(("👥 Food Receiver / NGO"))
    Guest(("🌐 Visitor / Guest"))
    DB[("🗄️ Database")]

    subgraph FoodShareSystem["FoodShare System Boundary"]
        UC1(["UC-01: Register Account"])
        UC2(["UC-02: User Login & Session"])
        UC3(["UC-03: Browse Surplus Food"])
        UC4(["UC-04: Search & Filter Food"])
        UC5(["UC-05: Post Food Donation"])
        UC6(["UC-06: View Dashboard & Metrics"])
        UC7(["UC-07: Delete Own Listing"])
        UC8(["UC-08: Claim Food Listing"])
        UC9(["UC-09: User Logout"])
        UC10(["UC-10: View SE Test Cases"])
    end

    Guest --> UC1
    Guest --> UC2
    Guest --> UC3
    Guest --> UC4
    Guest --> UC10

    Donor --> UC2
    Donor --> UC5
    Donor --> UC6
    Donor --> UC7
    Donor --> UC9

    Receiver --> UC2
    Receiver --> UC3
    Receiver --> UC4
    Receiver --> UC6
    Receiver --> UC8
    Receiver --> UC9

    UC1 -.->|"persists to"| DB
    UC2 -.->|"verifies against"| DB
    UC5 -.->|"inserts into"| DB
    UC7 -.->|"deletes from"| DB
    UC8 -.->|"updates status in"| DB
```

---

### 3. Detailed Use Case Specifications

#### UC-01: Register New Account
- **Primary Actor:** Food Donor / NGO Representative / Guest.
- **Preconditions:** The user has access to a web browser connected to the application.
- **Main Success Scenario:**
  1. User navigates to the Registration page (`/register`).
  2. User enters Full Name, valid Email address, Phone number, selects User Type, and provides a password with confirmation.
  3. User clicks "Create My Account".
  4. System validates non-empty inputs, email regex syntax, and password match.
  5. System verifies that the email address is not already registered.
  6. System hashes the password using Werkzeug cryptographic PBKDF2/SHA-256.
  7. System saves the user record into SQLite.
  8. System redirects user to the Login page with a success message.
- **Alternative Flow (Password Mismatch):**
  - At Step 4, if passwords do not match, the system alerts the user and prevents submission.
- **Alternative Flow (Duplicate Email):**
  - At Step 5, if the email exists, the system warns the user and prompts them to sign in.

#### UC-05: Post Surplus Food Donation
- **Primary Actor:** Food Donor.
- **Preconditions:** The user is logged in with an active session.
- **Main Success Scenario:**
  1. Donor clicks "Donate Food" in the navigation bar or dashboard.
  2. System displays the food donation form (`/donate`).
  3. Donor enters Food Name, Quantity/Portions, Category (Cooked, Raw, Bakery, etc.), Expiry date/time, Pickup location, Contact phone, and optional handling notes.
  4. Donor submits the form.
  5. System validates that mandatory fields are non-empty.
  6. System creates a new donation record in the `donations` table with status `'Available'`.
  7. System redirects to the Available Food page with a success confirmation message.
- **Postconditions:** The new donation is instantly visible to all community members and NGOs on the platform.

#### UC-08: Claim Food Listing
- **Primary Actor:** Food Receiver / NGO.
- **Preconditions:** The receiver is authenticated and the selected food item has status `'Available'`.
- **Main Success Scenario:**
  1. Receiver navigates to Available Food page (`/find-food`).
  2. Receiver locates a suitable food listing and clicks "Claim & Request Pickup".
  3. System verifies that the claimant is not the donor of the item.
  4. System updates the donation status to `'Claimed'` in the database.
  5. System logs the claim transaction in the `claims` table.
  6. System notifies the receiver with contact details to coordinate logistics.
- **Postconditions:** The item is marked as Claimed, preventing double-claiming by other parties.
