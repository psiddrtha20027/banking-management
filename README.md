# Global Trust Bank - Management System

A modern Banking Management System built with Python, CustomTkinter, and SQLite3.

## Features
- **Customer Accounts**: Create and manage accounts with unique account numbers.
- **Transactions**: Secure deposits, withdrawals, and transfers between accounts.
- **Loan Management**: Apply for loans and track application status.
- **Admin Panel**: Manage users, view transaction history, and approve/reject loan applications.
- **Modern UI**: Dark theme, smooth animations, and responsive design.

## Prerequisites
- Python 3.7+
- `customtkinter`
- `pillow`

## Installation
1. Clone the repository or download the files.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application
Run the `app.py` file:
```bash
python app.py
```

## Admin Credentials
- **Username**: `admin`
- **Password**: `admin123`

## Project Structure
- `app.py`: Main UI application.
- `banking_logic.py`: Core banking operations and database interactions.
- `database.py`: Database schema initialization.
- `banking.db`: SQLite database (generated on first run).
