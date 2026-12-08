-- FoodShare Database Schema
-- SQLite3 relational schema for Food Waste Management System

PRAGMA foreign_keys = ON;

-- Users Table: Stores registered donors, receivers, and NGOs
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    user_type TEXT NOT NULL DEFAULT 'Donor', -- 'Donor', 'Receiver / NGO', 'Volunteer'
    password_hash TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Food Donations Table: Stores surplus food listings
CREATE TABLE IF NOT EXISTS donations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donor_id INTEGER NOT NULL,
    food_name TEXT NOT NULL,
    quantity TEXT NOT NULL,
    food_type TEXT NOT NULL, -- 'Cooked Meals', 'Raw Groceries', 'Bakery Items', 'Fruits & Vegetables', 'Packaged & Canned', 'Dairy Products'
    pickup_location TEXT NOT NULL,
    expiry_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Available', -- 'Available', 'Claimed', 'Completed', 'Cancelled'
    contact_phone TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (donor_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Claims / Requests Table: Stores food claims made by receivers/NGOs
CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    donation_id INTEGER NOT NULL,
    claimer_id INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'Claimed', -- 'Claimed', 'Collected', 'Cancelled'
    message TEXT,
    claimed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (donation_id) REFERENCES donations(id) ON DELETE CASCADE,
    FOREIGN KEY (claimer_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_donations_status ON donations(status);
CREATE INDEX IF NOT EXISTS idx_donations_donor ON donations(donor_id);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
