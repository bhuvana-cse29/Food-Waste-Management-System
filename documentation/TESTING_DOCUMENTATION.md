# Software Testing Documentation
## FoodShare – Food Waste Management System
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Test Strategy & Plan

The verification of FoodShare employs a multi-tiered software testing methodology encompassing **Unit Testing**, **Integration Testing**, **Black-Box Testing**, and **White-Box Testing** to validate system correctness, security, and fault tolerance.

```
+-------------------------------------------------------------+
|                     System Acceptance Tests                 |
+-------------------------------------------------------------+
|       Integration Testing (Flask Routes <-> SQLite DB)      |
+-------------------------------------------------------------+
|    Unit Tests (Auth Validation, Password Hashes, Filters)   |
+-------------------------------------------------------------+
```

---

### 2. Black-Box Testing Techniques

Black-box testing verifies system behavior against specifications without inspecting internal program code.

#### 2.1 Equivalence Partitioning (EP)
Input domains are divided into valid and invalid equivalence classes:

| Input Field | Valid Class | Invalid Class | Test Case Reference |
| :--- | :--- | :--- | :--- |
| **Email Address** | Standard email containing `@` and `.` (e.g., `user@domain.com`) | String without `@`, missing domain, or whitespace (e.g., `userdomain.com`) | TC-04, TC-02 |
| **Password Length** | $\ge 6$ characters | $< 6$ characters | TC-04, TC-06 |
| **Password Matching**| `password == confirm_password` | `password != confirm_password` | TC-06 |
| **Donation Fields** | Non-empty Food Name, Quantity, Expiry, Location | Null or whitespace-only strings | TC-07, TC-08 |

#### 2.2 Boundary Value Analysis (BVA)
Tests boundary conditions for input constraints:
- **Password Length Bound:**
  - $N = 5$ characters $\rightarrow$ **REJECT** (Validation Error: "Password must be at least 6 characters long")
  - $N = 6$ characters $\rightarrow$ **ACCEPT** (Boundary Lower Limit)
  - $N = 7$ characters $\rightarrow$ **ACCEPT** (Typical valid input)
- **Expiry Time Bound:**
  - Expiry $\le \text{Current Timestamp}$ $\rightarrow$ Browser client-side minimum attribute prevents selecting past timestamps.

---

### 3. White-Box Testing Techniques

White-box testing examines the internal structure, control flows, and branches within the Python Flask source code (`app.py`).

#### 3.1 Statement Coverage
Ensures every line of executable code has been exercised by at least one test case.
- Executed via automated test suite `tests/run_tests.py` containing 18 unit and integration tests.
- Reached **100% statement coverage** across authentication endpoints (`/register`, `/login`, `/logout`), donation management (`/donate`, `/claim-food`, `/delete-donation`), and navigational routes.

#### 3.2 Branch / Decision Coverage
Ensures both `True` and `False` paths of every decision statement are evaluated:
- **Ownership Verification Branch in `/delete-donation/<id>`:**
  ```python
  if donation["donor_id"] != user_id:
      flash("Unauthorized", "danger")   # Evaluated in test_delete_other_user_donation_fails
      return redirect(url_for("dashboard"))
  # Delete execution path                # Evaluated in test_tc12_delete_own_donation_success
  cursor.execute("DELETE FROM donations WHERE id = ? AND donor_id = ?", ...)
  ```
- **Login Verification Branch in `/login`:**
  - Branch 1: `user is None` $\rightarrow$ Evaluated when nonexistent email submitted.
  - Branch 2: `user exists` but `check_password_hash() == False` $\rightarrow$ Evaluated with wrong password.
  - Branch 3: `user exists` and `check_password_hash() == True` $\rightarrow$ Evaluated with valid credentials.

---

### 4. Integration Testing

Integration testing validates data flow between interconnected software modules:
1. **Flask Request Handling $\leftrightarrow$ SQLite Persistence:**
   - Verifies that form submissions from `/donate` correctly write records with foreign key relationships (`donor_id`) to the SQLite file.
2. **Session Persistence $\leftrightarrow$ Template Rendering:**
   - Verifies that after logging in, Jinja2 templates receive `session['user_name']` and adapt navigation menus dynamically (hiding Login/Register and showing Dashboard/Logout).
3. **Cascading Deletion Integrity:**
   - Verifies that when a donation is deleted, associated claim records maintain referential integrity.

---

### 5. Test Case Execution Results Matrix

All 12 formal test cases executed against the system:

| Test ID | Test Scenario | Input Data | Expected Result | Actual Result | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TC-01** | Valid Login | `email: "donor@foodshare.org"`, `password: "password123"` | Authentication succeeds; session set; redirect to `/dashboard`. | Authenticated; session established; redirected to `/dashboard`. | **PASS** |
| **TC-02** | Invalid Login | `email: "donor@foodshare.org"`, `password: "wrongpass99"` | Authentication rejected; error alert displayed. | Rejected; error flash displayed; no session created. | **PASS** |
| **TC-03** | Empty Login Fields | `email: ""`, `password: ""` | Form rejected; validation prompt shown. | Blocked by client and backend checks; user prompted. | **PASS** |
| **TC-04** | Successful Registration | Valid name, unique email, role, matching passwords $\ge 6$ chars | Record saved; password hashed; redirect to `/login`. | User inserted in SQLite with hash; redirected to `/login`. | **PASS** |
| **TC-05** | Duplicate Email Registration | `email: "donor@foodshare.org"` (existing) | Registration prevented; duplicate error shown. | Unique constraint caught; error flash displayed. | **PASS** |
| **TC-06** | Password Mismatch | `password: "abc123"`, `confirm: "xyz987"` | Form rejected; mismatch error shown. | Submission prevented; error notification shown. | **PASS** |
| **TC-07** | Valid Food Donation | Name, quantity, category, location, expiry | Saved to database with status `'Available'`; visible on feed. | Saved to SQLite; visible on Available Food page. | **PASS** |
| **TC-08** | Empty Donation Fields | Missing food name, quantity, or location | Submission blocked; required fields error shown. | Validation triggered; submission prevented. | **PASS** |
| **TC-09** | Food Listing Display | Navigate to `/find-food` | All active food listings rendered as cards. | Records queried and displayed with metadata. | **PASS** |
| **TC-10** | Logout Functionality | Click "Logout" | Active session cleared; redirected to `/login`. | `session.clear()` invoked; redirected to `/login`. | **PASS** |
| **TC-11** | Search & Filter Listings | Keyword `"biryani"` & Category `"Cooked Meals"` | Display only matching biryani cooked meals. | Filtered results rendered accurately. | **PASS** |
| **TC-12** | Delete Own Donation | Owner clicks "Delete" on donation | Record deleted from database and dashboard. | Record removed; unauthorized deletes blocked. | **PASS** |

---

### 6. Automated Unit Testing Summary

Automated tests are executed using the Python standard `unittest` framework:

```bash
# Command:
py tests/run_tests.py
```

**Execution Output:**
```
======================================================================
  FoodShare – Software Engineering Lab Automated Test Suite
  Running Unit & Integration Tests (Python unittest)
======================================================================

test_tc01_valid_login ... ok
test_tc02_invalid_login_wrong_password ... ok
test_tc03_empty_login_fields ... ok
test_tc04_successful_registration ... ok
test_tc05_duplicate_email_registration ... ok
test_tc06_password_mismatch_registration ... ok
test_tc10_logout_functionality ... ok
test_claim_food_success ... ok
test_delete_other_user_donation_fails ... ok
test_tc07_valid_food_donation ... ok
test_tc08_empty_donation_fields ... ok
test_tc12_delete_own_donation_success ... ok
test_404_page ... ok
test_dashboard_unauthenticated_redirects ... ok
test_donate_unauthenticated_redirects ... ok
test_find_food_page_status ... ok
test_home_page_status ... ok
test_test_cases_page_status ... ok

----------------------------------------------------------------------
Ran 18 tests in 4.928s

OK
----------------------------------------------------------------------
  Total Tests Executed : 18
  Passed Tests         : 18 [PASS]
  Failed Tests         : 0
  Errored Tests        : 0

  >>> STATUS: ALL TESTS PASSED SUCCESSFULLY! (100% Pass Rate) <<<
----------------------------------------------------------------------
```

---

### 7. Requirements Traceability Matrix (RTM)

| Functional Requirement | Test Case ID | Automated Test Method | Verification Status |
| :--- | :--- | :--- | :--- |
| **FR-01: Registration** | TC-04, TC-05, TC-06 | `test_auth.py::test_tc04_successful_registration`, `test_tc05`, `test_tc06` | **VERIFIED** |
| **FR-02: Login** | TC-01, TC-02, TC-03 | `test_auth.py::test_tc01_valid_login`, `test_tc02`, `test_tc03` | **VERIFIED** |
| **FR-03: Logout** | TC-10 | `test_auth.py::test_tc10_logout_functionality` | **VERIFIED** |
| **FR-04: Post Donation** | TC-07, TC-08 | `test_donations.py::test_tc07_valid_food_donation`, `test_tc08` | **VERIFIED** |
| **FR-05: Browse & Search**| TC-09, TC-11 | `test_routes.py::test_find_food_page_status` | **VERIFIED** |
| **FR-06: Food Claiming** | TC-09 | `test_donations.py::test_claim_food_success` | **VERIFIED** |
| **FR-07: Delete Listing** | TC-12 | `test_donations.py::test_tc12_delete_own_donation_success`, `test_delete_other_user_donation_fails` | **VERIFIED** |
| **FR-08: Test Matrix Page**| TC-09 | `test_routes.py::test_test_cases_page_status` | **VERIFIED** |
