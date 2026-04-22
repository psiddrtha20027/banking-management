import sqlite3
import random
import bcrypt
import qrcode
import io
from datetime import datetime, timedelta

DB_NAME = "banking.db"

def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

# --- Security Helpers ---

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def check_password(password, hashed):
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except:
        return False

def log_activity(user_id, action, details="", conn=None):
    external_conn = conn is not None
    if not external_conn:
        conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("INSERT INTO activity_logs (user_id, action, details) VALUES (?, ?, ?)", 
                       (user_id, action, details))
        if not external_conn:
            conn.commit()
    except Exception as e:
        print(f"Error logging activity: {e}")
    finally:
        if not external_conn:
            conn.close()

# --- User Management ---

def register_user(username, password, full_name, email, phone, age, pan, aadhaar, transaction_pin):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        hashed_pw = hash_password(password)
        cursor.execute("""
            INSERT INTO users (username, password, transaction_pin, full_name, email, phone, age, pan_number, aadhaar_number, role, account_status) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'customer', 'active')
        """, (username, hashed_pw, transaction_pin, full_name, email, phone, age, pan, aadhaar))
        user_id = cursor.lastrowid
        log_activity(user_id, "Registration", "New user registered", conn=conn)
        conn.commit()
        return True, "Registration successful."
    except sqlite3.IntegrityError as e:
        if "username" in str(e): return False, "Username already exists."
        if "email" in str(e): return False, "Email already exists."
        return False, f"Registration error: {e}"
    except Exception as e:
        return False, f"Unexpected error: {e}"
    finally:
        conn.close()

def verify_transaction_pin(user_id, pin):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT transaction_pin FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        if row and str(row['transaction_pin']) == str(pin):
            return True
        return False
    finally:
        conn.close()

def login_user(username, password):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, password, full_name, role, account_status FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if user:
            u_id, u_name, u_pass, f_name, role, status = user['id'], user['username'], user['password'], user['full_name'], user['role'], user['account_status']
            if status == 'frozen':
                return {"error": "Account is frozen. Contact administrator."}
            
            if check_password(password, u_pass):
                log_activity(u_id, "Login", "Login successful", conn=conn)
                conn.commit()
                return {"id": u_id, "username": u_name, "full_name": f_name, "role": role, "status": status}
    finally:
        conn.close()
            
    return None

def update_user_details(user_id, full_name, email, phone, age, pan, aadhaar):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE users SET full_name=?, email=?, phone=?, age=?, pan_number=?, aadhaar_number=? 
            WHERE id=?
        """, (full_name, email, phone, age, pan, aadhaar, user_id))
        log_activity(user_id, "Profile Update", "KYC details updated", conn=conn)
        conn.commit()
        return True, "Profile updated."
    except Exception as e:
        return False, f"Update failed: {e}"
    finally:
        conn.close()

def update_transaction_pin(user_id, new_pin):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET transaction_pin=? WHERE id=?", (new_pin, user_id))
        log_activity(user_id, "Security Update", "Transaction PIN changed", conn=conn)
        conn.commit()
        return True, "PIN updated successfully."
    except Exception as e:
        return False, f"Failed to update PIN: {e}"
    finally:
        conn.close()

# --- Account Management ---

def create_account(user_id, account_type, nominee, initial_deposit, secondary_username=None):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        acc_no = f"BNK{random.randint(1000000000, 9999999999)}"
        
        secondary_user_id = None
        is_joint = 0
        if account_type == 'joint' and secondary_username:
            cursor.execute("SELECT id FROM users WHERE username = ?", (secondary_username,))
            row = cursor.fetchone()
            if not row:
                return False, "Secondary user not found."
            secondary_user_id = row['id']
            if secondary_user_id == user_id:
                return False, "Cannot create a joint account with yourself."
            is_joint = 1

        cursor.execute("""
            INSERT INTO accounts (user_id, secondary_user_id, account_number, account_type, balance, nominee_name, is_joint) 
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, secondary_user_id, acc_no, account_type, initial_deposit, nominee, is_joint))
        acc_id = cursor.lastrowid
        
        if initial_deposit > 0:
            cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'deposit', 'General', ?, 'Opening Deposit')", 
                           (acc_id, initial_deposit))
        
        log_activity(user_id, "Account Creation", f"New {account_type} account: {acc_no}", conn=conn)
        conn.commit()
        return True, f"Account {acc_no} created successfully."
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_user_accounts(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, account_number, account_type, balance, status, is_joint 
            FROM accounts 
            WHERE (user_id = ? OR secondary_user_id = ?) AND status != 'closed'
        """, (user_id, user_id))
        return cursor.fetchall()
    finally:
        conn.close()

# --- Transactions & Approvals ---

def request_transaction_approval(account_id, req_user_id, app_user_id, t_type, amount, receiver_acc=None):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO transaction_approvals (account_id, requesting_user_id, approving_user_id, type, amount, receiver_account)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (account_id, req_user_id, app_user_id, t_type, amount, receiver_acc))
        log_activity(req_user_id, "Approval Request", f"Requested {t_type} of {amount}", conn=conn)
        conn.commit()
        return True, "Large transaction queued for joint approval."
    finally:
        conn.close()

def get_pending_approvals(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT ta.id, a.account_number, u.full_name, ta.type, ta.amount, ta.receiver_account, ta.timestamp 
            FROM transaction_approvals ta
            JOIN accounts a ON ta.account_id = a.id
            JOIN users u ON ta.requesting_user_id = u.id
            WHERE ta.approving_user_id = ? AND ta.status = 'pending'
        """, (user_id,))
        return cursor.fetchall()
    finally:
        conn.close()

def process_approval(approval_id, action): # 'approved' or 'rejected'
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM transaction_approvals WHERE id = ?", (approval_id,))
        ta = cursor.fetchone()
        if not ta:
            return False, "Approval record not found."
        
        # ta = (id, account_id, req_user_id, app_user_id, type, amount, receiver_account, status, timestamp)
        account_id = ta['account_id']
        req_user_id = ta['requesting_user_id']
        t_type = ta['type']
        amount = ta['amount']
        receiver_acc = ta['receiver_account']
        app_user_id = ta['approving_user_id']
        
        if action == 'approved':
            # Execute the actual transaction
            if t_type == 'withdraw':
                success, msg = execute_withdrawal(account_id, amount, "Approved Withdrawal")
            elif t_type == 'transfer':
                success, msg = execute_transfer(account_id, receiver_acc, amount, "Approved Transfer")
            
            if not success:
                return False, msg
                
        cursor.execute("UPDATE transaction_approvals SET status = ? WHERE id = ?", (action, approval_id))
        log_activity(app_user_id, "Approval Processed", f"{action.capitalize()} {t_type} for user {req_user_id}", conn=conn)
        conn.commit()
        return True, f"Transaction {action}."
    finally:
        conn.close()

def execute_withdrawal(account_id, amount, description="Cash Withdrawal", category="General"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT balance, user_id FROM accounts WHERE id = ?", (account_id,))
        row = cursor.fetchone()
        if not row: return False, "Account not found."
        bal, u_id = row['balance'], row['user_id']
        if bal < amount:
            return False, "Insufficient funds."
        
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, account_id))
        cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'withdraw', ?, ?, ?)", 
                       (account_id, category, amount, description))
        log_activity(u_id, "Withdrawal", f"Withdrew {amount} from account {account_id}", conn=conn)
        conn.commit()
        return True, "Withdrawal successful."
    finally:
        conn.close()

def execute_transfer(sender_acc_id, receiver_acc_no, amount, description=None, category="General"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        cursor.execute("SELECT balance, account_number, user_id FROM accounts WHERE id = ?", (sender_acc_id,))
        s_row = cursor.fetchone()
        if not s_row: return False, "Sender account not found."
        if s_row['balance'] < amount:
            return False, "Insufficient funds."
        
        cursor.execute("SELECT id FROM accounts WHERE account_number = ? AND status='active'", (receiver_acc_no,))
        r_row = cursor.fetchone()
        if not r_row:
            return False, "Invalid recipient account."
        
        desc_out = description or f"To {receiver_acc_no}"
        desc_in = f"From {s_row['account_number']}"
        
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (amount, sender_acc_id))
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, r_row['id']))
        
        cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'transfer_out', ?, ?, ?)", 
                       (sender_acc_id, category, amount, desc_out))
        cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'transfer_in', 'General', ?, ?)", 
                       (r_row['id'], amount, desc_in))
        
        log_activity(s_row['user_id'], "Transfer", f"Transferred {amount} to {receiver_acc_no}", conn=conn)
        conn.commit()
        return True, "Transfer successful."
    finally:
        conn.close()

def deposit(account_id, amount, category="General"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM accounts WHERE id = ?", (account_id,))
        row = cursor.fetchone()
        if not row: return False, "Account not found."
        
        cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (amount, account_id))
        cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'deposit', ?, ?, 'Cash Deposit')", 
                       (account_id, category, amount))
        log_activity(row['user_id'], "Deposit", f"Deposited {amount} into account {account_id}", conn=conn)
        conn.commit()
        return True, "Deposit successful."
    finally:
        conn.close()

def withdraw(account_id, amount, user_id, category="General"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT is_joint, user_id, secondary_user_id FROM accounts WHERE id = ?", (account_id,))
        row = cursor.fetchone()
        if not row: return False, "Account not found."
        is_joint, u1, u2 = row['is_joint'], row['user_id'], row['secondary_user_id']
        
        if is_joint and amount > 50000:
            approver_id = u2 if user_id == u1 else u1
            return request_transaction_approval(account_id, user_id, approver_id, 'withdraw', amount)
        
        return execute_withdrawal(account_id, amount, "Cash Withdrawal", category)
    finally:
        conn.close()

def transfer(sender_acc_id, receiver_acc_no, amount, user_id, category="General"):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT is_joint, user_id, secondary_user_id FROM accounts WHERE id = ?", (sender_acc_id,))
        row = cursor.fetchone()
        if not row: return False, "Account not found."
        is_joint, u1, u2 = row['is_joint'], row['user_id'], row['secondary_user_id']
        
        if is_joint and amount > 50000:
            approver_id = u2 if user_id == u1 else u1
            return request_transaction_approval(sender_acc_id, user_id, approver_id, 'transfer', amount, receiver_acc_no)
        
        return execute_transfer(sender_acc_id, receiver_acc_no, amount, None, category)
    finally:
        conn.close()

# --- FD/RD Investments ---

def calculate_maturity(p, rate, months, type='FD', monthly_inst=0):
    t = months / 12
    if type == 'FD':
        # Compound Interest: A = P(1 + r/n)^nt. Using n=4 (quarterly)
        n = 4
        r = rate / 100
        a = p * (1 + r/n)**(n*t)
        return round(a, 2)
    else:
        # RD Maturity: M = R[(1+i)^n - 1] / [1 - (1+i)^-1/3]
        i = (rate / 100) / 4
        n_q = months / 3
        m = monthly_inst * ((1 + i)**n_q - 1) / (1 - (1 + i)**(-1/3))
        return round(m, 2)

def create_deposit(user_id, account_id, type, amount, months):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        
        # Check balance
        cursor.execute("SELECT balance FROM accounts WHERE id = ?", (account_id,))
        row = cursor.fetchone()
        if not row: return False, "Account not found."
        bal = row['balance']
        
        if type == 'FD':
            if bal < amount:
                return False, "Insufficient balance in linked account."
            rate = 7.5
            maturity_amt = calculate_maturity(amount, rate, months, 'FD')
            monthly_inst = 0
        else: # RD
            if bal < amount: # Initial installment
                return False, "Insufficient balance for first installment."
            rate = 7.0
            monthly_inst = amount
            maturity_amt = calculate_maturity(0, rate, months, 'RD', monthly_inst)
            amount = 0 # Principal is 0 for RD start, installments follow
            
        maturity_date = (datetime.now() + timedelta(days=30*months)).strftime('%Y-%m-%d %H:%M:%S')
        
        # Deduct initial amount/installment
        deduct_amt = amount if type == 'FD' else monthly_inst
        cursor.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (deduct_amt, account_id))
        cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'withdraw', 'Investment', ?, ?)", 
                       (account_id, deduct_amt, f"{type} Initiation"))
        
        cursor.execute("""
            INSERT INTO deposits (user_id, account_id, type, principal_amount, monthly_installment, interest_rate, tenure_months, maturity_amount, maturity_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (user_id, account_id, type, amount, monthly_inst, rate, months, maturity_amt, maturity_date))
        
        log_activity(user_id, f"{type} Creation", f"Created {type} for {months} months", conn=conn)
        conn.commit()
        return True, f"{type} created. Maturity Amount: ₹{maturity_amt:,.2f}"
    except Exception as e:
        return False, str(e)
    finally:
        conn.close()

def get_user_deposits(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, type, principal_amount, monthly_installment, interest_rate, tenure_months, maturity_amount, maturity_date, status FROM deposits WHERE user_id = ?", (user_id,))
        return cursor.fetchall()
    finally:
        conn.close()

# --- Existing Admin & Other Helpers ---

def admin_get_all_users():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, full_name, role, account_status FROM users WHERE role!='admin'")
        return cursor.fetchall()
    finally:
        conn.close()

def admin_toggle_user_status(user_id, current_status):
    new_status = 'frozen' if current_status == 'active' else 'active'
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET account_status=? WHERE id=?", (new_status, user_id))
        log_activity(user_id, "Status Toggle", f"Status changed to {new_status}", conn=conn)
        conn.commit()
        return True
    finally:
        conn.close()

def admin_get_all_loans():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT loans.id, users.full_name, loans.amount, loans.status 
            FROM loans JOIN users ON loans.user_id = users.id WHERE loans.status='pending'
        """)
        return cursor.fetchall()
    finally:
        conn.close()

def admin_approve_loan(loan_id, status):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE loans SET status=? WHERE id=?", (status, loan_id))
        if status == 'approved':
            cursor.execute("SELECT user_id, amount FROM loans WHERE id=?", (loan_id,))
            l_row = cursor.fetchone()
            if l_row:
                cursor.execute("SELECT id FROM accounts WHERE user_id=? AND status='active' LIMIT 1", (l_row['user_id'],))
                a_row = cursor.fetchone()
                if a_row:
                    cursor.execute("UPDATE accounts SET balance = balance + ? WHERE id=?", (l_row['amount'], a_row['id']))
                    cursor.execute("INSERT INTO transactions (account_id, type, category, amount, description) VALUES (?, 'loan_disbursement', 'General', ?, 'Loan Credit')", 
                                   (a_row['id'], l_row['amount']))
                    log_activity(l_row['user_id'], "Loan Approval", f"Loan {loan_id} approved and credited", conn=conn)
        conn.commit()
        return True
    finally:
        conn.close()

def get_transactions(account_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT type, amount, category, description, timestamp FROM transactions WHERE account_id=? ORDER BY timestamp DESC", (account_id,))
        return cursor.fetchall()
    finally:
        conn.close()

def generate_qr_code(data):
    print(f"generate_qr_code called with data: {data}")
    try:
        qr = qrcode.QRCode(version=1, error_correction=qrcode.constants.ERROR_CORRECT_L, box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        print("QR code PIL Image created successfully.")
        return img
    except Exception as e:
        print(f"Error generating QR code: {e}")
        return None

def apply_loan(user_id, amount, tenure, purpose):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT SUM(balance) FROM accounts WHERE user_id=?", (user_id,))
        row = cursor.fetchone()
        total_bal = row[0] if row and row[0] else 0
        score = int((total_bal / 500) + 300)
        score = min(900, max(300, score))
        emi = (amount * 1.105) / tenure
        cursor.execute("INSERT INTO loans (user_id, amount, tenure_months, interest_rate, emi, purpose) VALUES (?, ?, ?, 10.5, ?, ?)", 
                       (user_id, amount, tenure, emi, purpose))
        log_activity(user_id, "Loan Application", f"Applied for loan of {amount}", conn=conn)
        conn.commit()
        return True, f"Application submitted. Predicted Credit Score: {score}"
    finally:
        conn.close()

def calculate_emi(p, n, r):
    r_mon = (r/100)/12
    if r_mon == 0: return p/n
    return (p * r_mon * (1+r_mon)**n) / ((1+r_mon)**n - 1)

def close_account(aid):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT user_id FROM accounts WHERE id=?", (aid,))
        row = cursor.fetchone()
        cursor.execute("UPDATE accounts SET status='closed' WHERE id=?", (aid,))
        if row:
            log_activity(row['user_id'], "Account Closure", f"Account {aid} closed", conn=conn)
        conn.commit()
        return True, "Account closed."
    finally:
        conn.close()

def admin_get_pending_users():
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT id, username, full_name, email, phone FROM users WHERE account_status = 'pending'")
        return cursor.fetchall()
    finally:
        conn.close()

def admin_approve_user(uid, status):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("UPDATE users SET account_status=? WHERE id=?", (status, uid))
        log_activity(uid, "Admin Status Change", f"Status changed to {status}", conn=conn)
        conn.commit()
        return True
    finally:
        conn.close()

def get_user_loans(uid):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT amount, tenure_months, emi, purpose, status, timestamp FROM loans WHERE user_id=?", (uid,))
        return cursor.fetchall()
    finally:
        conn.close()

def get_spending_analytics(user_id):
    conn = get_connection()
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT category, SUM(amount) 
            FROM transactions 
            JOIN accounts ON transactions.account_id = accounts.id 
            WHERE (accounts.user_id = ? OR accounts.secondary_user_id = ?) 
            AND transactions.type IN ('withdraw', 'transfer_out')
            GROUP BY category
        """, (user_id, user_id))
        return cursor.fetchall()
    finally:
        conn.close()
