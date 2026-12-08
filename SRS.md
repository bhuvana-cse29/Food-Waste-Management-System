# Software Requirements Specification (SRS)
## FoodShare – Food Waste Management System
**Document Version:** 1.0  
**Standard:** IEEE Std 830-1998 Format  
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Introduction

#### 1.1 Purpose
The purpose of this document is to specify the complete functional, non-functional, and interface requirements for the **FoodShare – Food Waste Management System**. This web application facilitates the collection and real-time redistribution of surplus edible food from commercial kitchens, restaurants, catering companies, supermarkets, and households to community shelters, orphanages, non-governmental organizations (NGOs), and individuals facing food insecurity.

#### 1.2 Document Conventions
- **Requirement Identifiers:** 
  - `FR-xx`: Functional Requirement
  - `NFR-xx`: Non-Functional Requirement
- **Severity Levels:** Mandatory, Highly Desirable, Optional.

#### 1.3 Intended Audience
This specification is intended for Software Engineering evaluators, academic lab examiners, software architects, backend developers, frontend designers, and Quality Assurance (QA) engineers.

#### 1.4 Project Scope
FoodShare is an interactive, responsive web system developed using Python Flask, SQLite, HTML5, CSS3, and JavaScript. The software bridges the logistics barrier between surplus food generators and charitable consumers, minimizing greenhouse gas emissions resulting from decomposing organic waste in municipal landfills.

---

### 2. Overall Description

#### 2.1 Product Perspective
FoodShare functions as an independent, lightweight, client-server web application following the Model-View-Controller (MVC) architectural pattern:
- **Client Tier:** Web browser executing HTML5, CSS3, and JavaScript.
- **Application Tier:** Python Flask WSGI web framework handling routing, business rules, and security.
- **Database Tier:** SQLite3 relational database storing user profiles, donation listings, and claim logs.

#### 2.2 User Classes & Characteristics
1. **Food Donor (Restaurant / Caterer / Individual):**
   - Possesses surplus prepared or raw food.
   - Requires quick, frictionless mechanisms to post listings with short expiration windows.
2. **Food Receiver / NGO / Welfare Home:**
   - Seeks nutritional meals for shelter residents.
   - Needs real-time visibility into local food availability, portion counts, and pickup directions.
3. **Community Volunteer:**
   - Assists with local transportation and distribution coordination.
4. **Academic Lab Evaluator:**
   - Inspects software engineering artifacts, test suites, architecture diagrams, and database schemas.

#### 2.3 Operating Environment
- **Operating System:** Cross-platform (Windows 10/11, Linux, macOS).
- **Runtime Environment:** Python 3.10+ with Flask 3.0+.
- **Browser Compatibility:** Google Chrome 90+, Mozilla Firefox 85+, Microsoft Edge 90+, Safari 14+.
- **Database:** SQLite 3.x embedded database engine.

#### 2.4 Design and Implementation Constraints
- **Lightweight Architecture:** Must run locally on student laptops and university lab systems without requiring external cloud accounts or paid third-party APIs.
- **Security:** Passwords must never be stored in plaintext; one-way cryptographic hashing (PBKDF2/SHA-256) is mandatory.
- **Relational Integrity:** Foreign key enforcement (`PRAGMA foreign_keys = ON`) must be maintained.

---

### 3. External Interface Requirements

#### 3.1 User Interfaces
- Responsive graphical interface utilizing a clean emerald green and white ecological theme.
- Navigation bar containing persistent access to Home, Find Food, Donate Food, Test Cases, Dashboard, and Authentication state.
- Form controls with instant client-side input validation and error feedback.

#### 3.2 Hardware Interfaces
- Standard network interface controller supporting local loopback (`127.0.0.1:5000`).
- Minimum hardware requirement: 2 GHz dual-core CPU, 2 GB RAM, 200 MB disk space.

#### 3.3 Software Interfaces
- **Flask Framework:** Web server gateway and template rendering engine (Jinja2).
- **SQLite3 Library:** In-process relational database management.
- **Werkzeug Security:** Cryptographic password hashing and verification.

---

### 4. System Features & Functional Requirements

#### 4.1 Module 1: User Authentication & Profile Management
- **FR-01: User Registration**
  - *Input:* Full Name, Email, Phone Number, Role (Donor / Receiver / Volunteer), Password, Confirm Password.
  - *Processing:* Validate email syntax; ensure password length $\ge 6$; verify passwords match; verify email uniqueness; generate hash using `generate_password_hash()`; store record in `users` table.
  - *Output:* Redirect to `/login` with success alert.
- **FR-02: User Login**
  - *Input:* Email, Password.
  - *Processing:* Query user by email; verify hash via `check_password_hash()`; generate server session.
  - *Output:* Redirect to `/dashboard` with session state active.
- **FR-03: User Logout**
  - *Processing:* Clear server session dictionary.
  - *Output:* Redirect to `/login` with confirmation flash.

#### 4.2 Module 2: Surplus Food Donation Management
- **FR-04: Post Food Donation**
  - *Input:* Food Name, Quantity, Category, Pickup Location Address, Expiration Date & Time, Contact Phone, Notes.
  - *Processing:* Verify donor authentication; validate mandatory non-empty fields; insert record linked by `donor_id`; assign initial status `'Available'`.
  - *Output:* Success notification and listing displayed on public and dashboard feeds.
- **FR-05: Browse & Search Available Food**
  - *Input:* Optional search keyword `q`, category filter `type`, status selector `status`.
  - *Processing:* Execute dynamic parameterized SQL query against `donations` table.
  - *Output:* Render matching food cards containing portion sizes, location, expiry, and donor details.
- **FR-06: Food Claiming Workflow**
  - *Input:* Donation ID, Receiver User Session.
  - *Processing:* Ensure claimant is authenticated; prevent donor from claiming own listing; verify listing is currently `'Available'`; atomically update status to `'Claimed'`; record claim entry in `claims` table.
  - *Output:* Update card status to Claimed and notify claimant.
- **FR-07: Delete Food Donation**
  - *Input:* Donation ID, Current User Session.
  - *Processing:* Check ownership authorization (`donor_id == session['user_id']`); delete donation record.
  - *Output:* Remove listing from database and update user dashboard.

#### 4.3 Module 3: Verification & Quality Assurance
- **FR-08: Test Cases Execution Page**
  - *Input:* User requests `/test-cases`.
  - *Processing:* Load structured test case table detailing inputs, expected results, actual outputs, and pass statuses.
  - *Output:* Render responsive IEEE standard test matrix.

---

### 5. Non-Functional Requirements

- **NFR-01: Performance:** Page response time must not exceed 250 milliseconds on localhost.
- **NFR-02: Security:** All passwords hashed with PBKDF2:SHA256 with random salt; protected routes enforce `@login_required` decorator.
- **NFR-03: Usability:** Intuitive interface compliant with WCAG 2.1 accessibility guidelines, operable on mobile and desktop viewports.
- **NFR-04: Reliability:** Zero unhandled server crashes; graceful 404/500 error handlers implemented.
- **NFR-05: Maintainability:** Clean separation of concerns across templates, stylesheets, scripts, routes, and database scripts.
- **NFR-06: Portability:** Runs identically on Windows, Linux, and macOS without platform-specific modifications.
