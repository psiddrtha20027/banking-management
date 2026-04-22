import sqlite3
import os
import bcrypt

DB_NAME = "banking.db"

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            transaction_pin TEXT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            age INTEGER,
            pan_number TEXT UNIQUE,
            aadhaar_number TEXT UNIQUE,
            role TEXT DEFAULT 'customer',
            account_status TEXT DEFAULT 'active',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Accounts Table - Enhanced for Joint Accounts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            secondary_user_id INTEGER, -- For Joint Accounts
            account_number TEXT UNIQUE NOT NULL,
            account_type TEXT NOT NULL, -- 'savings', 'current', 'joint'
            balance REAL DEFAULT 0.0,
            nominee_name TEXT,
            is_joint INTEGER DEFAULT 0,
            status TEXT DEFAULT 'active',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (secondary_user_id) REFERENCES users(id)
        )
    ''')

    # Deposits Table (FD/RD)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS deposits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            account_id INTEGER NOT NULL,
            type TEXT NOT NULL, -- 'FD', 'RD'
            principal_amount REAL NOT NULL,
            monthly_installment REAL, -- Only for RD
            interest_rate REAL NOT NULL,
            tenure_months INTEGER NOT NULL,
            maturity_amount REAL NOT NULL,
            maturity_date DATETIME NOT NULL,
            status TEXT DEFAULT 'active', -- 'active', 'matured', 'closed'
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    ''')

    # Transaction Approvals (For large joint transactions)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transaction_approvals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            requesting_user_id INTEGER NOT NULL,
            approving_user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            receiver_account TEXT,
            status TEXT DEFAULT 'pending', -- 'pending', 'approved', 'rejected'
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id),
            FOREIGN KEY (requesting_user_id) REFERENCES users(id),
            FOREIGN KEY (approving_user_id) REFERENCES users(id)
        )
    ''')

    # Transactions Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            account_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            amount REAL NOT NULL,
            description TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (account_id) REFERENCES accounts(id)
        )
    ''')

    # Activity Logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            action TEXT NOT NULL,
            details TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Loans Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            tenure_months INTEGER NOT NULL,
            interest_rate REAL NOT NULL,
            emi REAL NOT NULL,
            purpose TEXT,
            status TEXT DEFAULT 'pending',
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    ''')

    # Admin Account
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        hashed_admin_pw = hash_password('admin123')
        cursor.execute("INSERT INTO users (username, password, transaction_pin, full_name, role, account_status) VALUES (?, ?, ?, ?, ?, ?)", 
                       ('admin', hashed_admin_pw, '1693', 'System Administrator', 'admin', 'active'))

    conn.commit()
    conn.close()

if __name__ == "__main__":
    if os.path.exists(DB_NAME):
        try:
            os.remove(DB_NAME)
        except PermissionError:
            print("Error: Close app before resetting.")
            exit(1)
    init_db()
    print("Database initialized with High-End features (Joint, FD/RD, Approvals).")
