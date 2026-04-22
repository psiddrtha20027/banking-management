import banking_logic
import database
import sqlite3
import os

def seed_sample_data():
    print("--- Seeding Diverse Professional Sample Data ---")
    
    # 1. Reset Database to ensure clean state
    if os.path.exists("banking.db"):
        try:
            os.remove("banking.db")
        except PermissionError:
            print("Error: Database file is locked. Please close any other processes using it.")
            return

    database.init_db()
    print("Database reset and initialized with professional schema.")

    # 2. Register Alice with Persona Details
    banking_logic.register_user(
        "alice123", "password", "Alice Smith", "alice@example.com", 
        "9876543210", 28, "ABCDE1234F", "123456789012", "1693"
    )
    
    # 3. Register Bob with Persona Details
    banking_logic.register_user(
        "bob456", "password", "Bob Jones", "bob@example.com", 
        "8765432109", 35, "FGHIJ5678K", "987654321098", "1693"
    )

    # 4. Get their IDs
    conn = banking_logic.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = 'alice123'")
    alice_id = cursor.fetchone()[0]
    cursor.execute("SELECT id FROM users WHERE username = 'bob456'")
    bob_id = cursor.fetchone()[0]
    conn.close()

    # 5. Admin Approves Alice and Bob
    banking_logic.admin_approve_user(alice_id, 'active')
    banking_logic.admin_approve_user(bob_id, 'active')

    # 6. Create Accounts
    banking_logic.create_account(alice_id, 'savings', 'John Smith', 25000.0)
    banking_logic.create_account(bob_id, 'savings', 'Mary Jones', 15000.0)
    
    # Fetch account IDs and numbers
    conn = banking_logic.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, account_number FROM accounts WHERE user_id = ?", (alice_id,))
    alice_acc_id, alice_acc_no = cursor.fetchone()
    cursor.execute("SELECT id, account_number FROM accounts WHERE user_id = ?", (bob_id,))
    bob_acc_id, bob_acc_no = cursor.fetchone()
    conn.close()
    print(f"Alice Vault ID: {alice_acc_no}")
    print(f"Bob   Vault ID: {bob_acc_no}")

    # 7. Diverse Transactions for Alice (to populate Analytics)
    # Withdrawals with categories
    banking_logic.withdraw(alice_acc_id, 1200.0, alice_id, category="Food")
    banking_logic.withdraw(alice_acc_id, 3500.0, alice_id, category="Shopping")
    banking_logic.withdraw(alice_acc_id, 800.0, alice_id, category="Entertainment")
    banking_logic.withdraw(alice_acc_id, 2100.0, alice_id, category="Bills")
    banking_logic.withdraw(alice_acc_id, 1500.0, alice_id, category="Food")
    banking_logic.withdraw(alice_acc_id, 5000.0, alice_id, category="Investment")
    banking_logic.withdraw(alice_acc_id, 450.0, alice_id, category="Entertainment")
    
    # Transfers with categories
    banking_logic.transfer(alice_acc_id, bob_acc_no, 2500.0, alice_id, category="Family")
    banking_logic.transfer(alice_acc_id, bob_acc_no, 1200.0, alice_id, category="Services")

    # Deposits
    banking_logic.deposit(alice_acc_id, 10000.0, category="Salary")
    banking_logic.deposit(alice_acc_id, 500.0, category="General")

    print("Alice: Added 12 diverse transactions across Food, Shopping, Bills, Investment, etc.")

    # 8. Bob Transactions
    banking_logic.deposit(bob_acc_id, 2000.0, category="General")
    banking_logic.withdraw(bob_acc_id, 1000.0, bob_id, category="Food")

    # 9. Loan for Alice
    banking_logic.apply_loan(alice_id, 75000.0, 24, "Home Renovation")
    conn = banking_logic.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM loans WHERE user_id = ? AND status = 'pending'", (alice_id,))
    alice_loan_id = cursor.fetchone()[0]
    conn.close()
    banking_logic.admin_approve_loan(alice_loan_id, 'approved')

    print("\n--- Seeding Complete ---")
    print("Admin: admin / admin123")
    print("Customer: alice123 / password")
    print(f"Use Bob's Vault ID above as the Recipient Vault ID when sending from Alice.")

if __name__ == "__main__":
    seed_sample_data()
