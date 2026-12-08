# Data Flow Diagram (DFD) Documentation
## FoodShare – Food Waste Management System
**Academic Target:** B.Tech Computer Science & Engineering – Software Engineering Lab  

---

### 1. Data Flow Diagram – Level 0 (Context Level Diagram)

The Level 0 Context Diagram depicts the entire FoodShare application as a single process interacting with its external entities.

```mermaid
flowchart TD
    Donor["👤 Food Donor"]
    Receiver["👥 Food Receiver / NGO"]
    System(("0.0 FoodShare System"))
    Admin["🎓 Evaluator / Admin"]

    Donor -->|"Donation Details, Credentials"| System
    System -->|"Donation Confirmation, Dashboard Stats"| Donor

    Receiver -->|"Claim Requests, Search Criteria"| System
    System -->|"Available Food Feeds, Donor Contacts"| Receiver

    Admin -->|"Inspection Requests"| System
    System -->|"Test Suite Results, SE Documentation"| Admin
```

---

### 2. Data Flow Diagram – Level 1 (Major System Processes)

The Level 1 DFD decomposes the system into four core functional processes:
1. `1.0 Authenticate & Manage Users`
2. `2.0 Process Food Donations`
3. `3.0 Search & Filter Surplus Food`
4. `4.0 Manage Claims & Redistribution`

```mermaid
flowchart TD
    subgraph ExternalEntities["External Entities"]
        Donor["👤 Food Donor"]
        Receiver["👥 Food Receiver / NGO"]
    end

    subgraph Processes["System Processes"]
        P1(("1.0 User Authentication"))
        P2(("2.0 Manage Donations"))
        P3(("3.0 Search & Filter"))
        P4(("4.0 Process Claims"))
    end

    subgraph DataStores["Data Stores"]
        D1[("D1: Users Store")]
        D2[("D2: Donations Store")]
        D3[("D3: Claims Store")]
    end

    %% User Auth Flows
    Donor -->|"Reg/Login Info"| P1
    Receiver -->|"Reg/Login Info"| P1
    P1 -->|"Store User Profile"| D1
    D1 -->|"Validate Credentials"| P1
    P1 -->|"Session Tokens"| Donor
    P1 -->|"Session Tokens"| Receiver

    %% Donation Flows
    Donor -->|"Surplus Food Info"| P2
    P2 -->|"Insert / Delete Listing"| D2
    D2 -->|"Listing Confirmation"| P2
    P2 -->|"Dashboard Status"| Donor

    %% Search Flows
    Receiver -->|"Keywords, Category"| P3
    D2 -->|"Read Active Records"| P3
    P3 -->|"Filtered Listings"| Receiver

    %% Claim Flows
    Receiver -->|"Claim Food Request"| P4
    P4 -->|"Update Status: Claimed"| D2
    P4 -->|"Insert Claim Record"| D3
    P4 -->|"Pickup Details"| Receiver
```

---

### 3. Data Flow Diagram – Level 2 (Decomposition of Process 2.0: Manage Donations)

```mermaid
flowchart TD
    Donor["👤 Logged-in Donor"]
    P2_1(("2.1 Validate Input Fields"))
    P2_2(("2.2 Format Expiry & Attributes"))
    P2_3(("2.3 Persist Donation Record"))
    P2_4(("2.4 Verify Ownership for Deletion"))
    P2_5(("2.5 Remove Donation Record"))
    D2[("D2: Donations Table")]

    Donor -->|"Submit Form (Name, Qty, Expiry, Loc)"| P2_1
    P2_1 -->|"Validated Payload"| P2_2
    P2_1 -.->|"Validation Error"| Donor
    P2_2 -->|"Sanitized Record"| P2_3
    P2_3 -->|"INSERT Record"| D2
    P2_3 -->|"Success Flash"| Donor

    Donor -->|"Request Deletion (Donation ID)"| P2_4
    P2_4 -->|"Check donor_id == session[user_id]"| D2
    P2_4 -->|"Authorized ID"| P2_5
    P2_5 -->|"DELETE Record"| D2
    P2_5 -->|"Deletion Confirmation"| Donor
```

---

### 4. Data Flow Dictionary

| Data Flow Name | Source | Destination | Composition / Fields |
| :--- | :--- | :--- | :--- |
| **User_Registration_Data** | User | Process 1.0 | `name, email, phone, user_type, password, confirm_password` |
| **User_Credentials** | User | Process 1.0 | `email, password` |
| **Donation_Payload** | Donor | Process 2.0 | `donor_id, food_name, quantity, food_type, pickup_location, expiry_date, contact_phone, notes` |
| **Search_Filter_Query** | Receiver | Process 3.0 | `query_string, food_category, status_flag` |
| **Claim_Transaction** | Receiver | Process 4.0 | `donation_id, claimer_id, status, claim_timestamp` |
| **Donation_Deletion_Request** | Donor | Process 2.0 | `donation_id, session_user_id` |
