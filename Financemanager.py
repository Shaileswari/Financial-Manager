#!/usr/bin/env python3
# Financemanager.py
# Improved Personal Finance Manager (single-file) — ready to run.

import csv
import os
from datetime import datetime
import sys

# Try to import pandas; if not installed, show a helpful message and exit.
try:
    import pandas as pd
except Exception:
    print("Required package 'pandas' is not installed.")
    print("Install it by running: pip install pandas")
    sys.exit(1)

# ---------- File to store transactions ----------
DATA_FILE = "transactions.csv"

# ---------- Create CSV with headers if not present ----------
def initialize_file():
    """Create DATA_FILE with headers if it doesn't exist, otherwise ensure headers match."""
    headers = ["Date", "Category", "Description", "Amount"]
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(headers)
        print(f"✅ Created new transactions file: {DATA_FILE}")
    else:
        # If file exists but is empty, write headers
        if os.path.getsize(DATA_FILE) == 0:
            with open(DATA_FILE, mode="w", newline="", encoding="utf-8") as file:
                writer = csv.writer(file)
                writer.writerow(headers)
            print(f"✅ Created headers in existing empty file: {DATA_FILE}")
        else:
            print(f"✅ Transactions file loaded: {DATA_FILE}")

# ---------- Add a new transaction ----------
def add_transaction():
    """Ask user for transaction details and append to CSV."""
    try:
        date_str = input("📅 Enter date (YYYY-MM-DD) [leave empty = today]: ").strip()
        if not date_str:
            date_str = datetime.now().date().isoformat()
        else:
            # validate/parsing (if invalid, will become NaT later)
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                print("⚠️ Invalid date format. Use YYYY-MM-DD. Transaction cancelled.\n")
                return

        category = input("🏷️ Enter category (e.g., Food, Travel, Salary): ").strip() or "Uncategorized"
        description = input("📝 Enter description: ").strip()
        amt_raw = input("💰 Enter amount (use negative for expenses, e.g. -500): ").strip()
        amount = float(amt_raw)

        with open(DATA_FILE, mode="a", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow([date_str, category, description, amount])
        print("✅ Transaction added successfully!\n")
    except ValueError:
        print("⚠️ Amount must be a number (e.g., 2000 or -500). Transaction cancelled.\n")
    except (KeyboardInterrupt, EOFError):
        print("\n⚠️ Input cancelled. Returning to menu.\n")

# ---------- Load dataframe helper ----------
def _load_dataframe():
    """Load CSV into a pandas DataFrame and ensure correct dtypes. Returns empty df if file has no data."""
    try:
        df = pd.read_csv(DATA_FILE)
    except pd.errors.EmptyDataError:
        # create empty dataframe with columns
        df = pd.DataFrame(columns=["Date", "Category", "Description", "Amount"])
    # Ensure Amount exists and is numeric
    if "Amount" in df.columns:
        df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0)
    else:
        df["Amount"] = 0
    return df

# ---------- View balance ----------
def view_balance():
    df = _load_dataframe()
    total_income = df[df["Amount"] > 0]["Amount"].sum()
    total_expense = df[df["Amount"] < 0]["Amount"].sum()
    balance = total_income + total_expense
    print("\n💵 ------- Balance Summary ------- 💵")
    print(f"Total Income   : ₹{total_income:.2f}")
    print(f"Total Expense  : ₹{abs(total_expense):.2f}")
    print(f"Current Balance: ₹{balance:.2f}\n")

# ---------- Show category summary ----------
def category_summary():
    df = _load_dataframe()
    if df.empty or df["Amount"].sum() == 0:
        print("⚠️ No transactions found.\n")
        return
    summary = df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
    print("\n📊 ------- Category Summary ------- 📊")
    print(summary.to_string())
    print()

# ---------- Show monthly summary ----------
def monthly_summary():
    df = _load_dataframe()
    if df.empty:
        print("⚠️ No transactions found.\n")
        return
    # Convert Date to datetime, ignoring invalid dates
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    if df["Date"].isna().all():
        print("⚠️ No valid dates found in transactions.\n")
        return
    df["Month"] = df["Date"].dt.to_period("M")
    summary = df.groupby("Month")["Amount"].sum()
    print("\n🗓️ ------- Monthly Summary ------- 🗓️")
    # Convert Period index to string for clearer printing
    print(summary.rename_axis("Month").to_string())
    print()

# ---------- Export to Excel ----------
def export_to_excel():
    df = _load_dataframe()
    excel_file = "finance_summary.xlsx"
    try:
        df.to_excel(excel_file, index=False)
        print(f"✅ Data exported successfully to {excel_file}\n")
    except Exception as e:
        print(f"❌ Export failed: {e}\n")

# ---------- Main Menu ----------
def main():
    initialize_file()
    print("\nProgram started successfully! Waiting for input...\n")
    while True:
        try:
            print("📘 Personal Finance Manager")
            print("1️⃣  Add transaction")
            print("2️⃣  View balance")
            print("3️⃣  Show category summary")
            print("4️⃣  Show monthly summary")
            print("5️⃣  Export to Excel")
            print("6️⃣  Exit")
            choice = input("Enter your choice (1-6): ").strip()
            if choice == "1":
                add_transaction()
            elif choice == "2":
                view_balance()
            elif choice == "3":
                category_summary()
            elif choice == "4":
                monthly_summary()
            elif choice == "5":
                export_to_excel()
            elif choice == "6":
                print("👋 Exiting... Goodbye!")
                break
            else:
                print("⚠️ Invalid choice. Please enter a number between 1 and 6.\n")
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Exiting... Goodbye!")
            break

# ---------- Execute ----------
if __name__ == "__main__":
    main()
