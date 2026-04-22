import banking_logic
import database
import sqlite3
import os

def setup_siddu():
    print("Setting up user 'siddu'...")
    
    # 1. Register User with unique details
    # username, password, full_name, email, phone, age, pan, aadhaar
    success, msg = banking_logic.register_user(
        "siddu", 
        "9381410806", 
        "Siddartha Elite", 
        "siddu_unique@elite.com", 
        "9381410806", 
        21, 
        "SIDDU1234P", 
        "999988887777",
        "1693"
    )
    print(f"Registration: {msg}")

    # 2. Approve User (Admin action)
    conn = banking_logic.get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = 'siddu'")
    user_row = cursor.fetchone()
    if not user_row:
        print("Error: User siddu not found after registration.")
        return
    user_id = user_row[0]
    
    # Correct column name is account_status
    cursor.execute("UPDATE users SET account_status = 'active' WHERE id = ?", (user_id,))
    conn.commit()
    print("User 'siddu' approved.")

    # 3. Create Accounts
    res = banking_logic.create_account(user_id, "savings", "Nominee Sid", 50000)
    if res[0]:
        print(f"Savings Account Created successfully.")
    else:
        print(f"Failed to create savings account: {res[1]}")
        return

    # Get the account id
    cursor.execute("SELECT id FROM accounts WHERE user_id = ? AND account_type = 'savings'", (user_id,))
    acc1_id = cursor.fetchone()[0]
    
    res2 = banking_logic.create_account(user_id, "current", "Nominee Sid Corp", 100000)
    if res2[0]:
        print(f"Current Account Created successfully.")
    else:
        print(f"Failed to create current account: {res2[1]}")
        return

    cursor.execute("SELECT id FROM accounts WHERE user_id = ? AND account_type = 'current'", (user_id,))
    acc2_id = cursor.fetchone()[0]

    # 4. Add Transactions
    # deposit(account_id, amount, category="General")
    # withdraw(account_id, amount, user_id, category="General")
    
    # Savings transactions
    banking_logic.deposit(acc1_id, 25000, "Salary")
    banking_logic.withdraw(acc1_id, 5000, user_id, "Shopping")
    banking_logic.withdraw(acc1_id, 2000, user_id, "Food")
    
    # Current transactions
    banking_logic.deposit(acc2_id, 50000, "Business")
    banking_logic.withdraw(acc2_id, 15000, user_id, "Services")
    banking_logic.withdraw(acc2_id, 8000, user_id, "Bills")

    # 5. Add an FD
    # create_deposit(user_id, account_id, type, amount, tenure)
    banking_logic.create_deposit(user_id, acc1_id, "FD", 25000, 24)
    print("FD for ₹25,000 created.")

    conn.close()
    print("User 'siddu' setup with transactions complete.")

if __name__ == "__main__":
    setup_siddu()
