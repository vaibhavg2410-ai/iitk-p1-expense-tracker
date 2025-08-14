
# Personal Expense Tracker
# ---------------------------------------------
# Features:
# - Add expenses (date YYYY-MM-DD, category, amount, description)
# - View expenses (with validation; skips incomplete/invalid entries)
# - Set & track monthly budget (warn on exceed, show remaining)
# - Save & load expenses to/from CSV
# - Interactive, menu-driven interface
#
# Usage:
#   python expense_tracker.py
#
# CSV file used: expenses.csv (in the same directory)

import csv
import os
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import List, Dict, Optional, Tuple

CSV_FILE = "expenses.csv"

REQUIRED_FIELDS = ["date", "category", "amount", "description"]

@dataclass
class Expense:
    date: str        # YYYY-MM-DD
    category: str    # e.g., Food, Travel
    amount: float    # e.g., 15.50
    description: str # brief description

def is_valid_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False

def sanitize_amount(value: str) -> Optional[float]:
    try:
        amount = float(value)
        if amount < 0:
            return None
        return round(amount, 2)
    except (TypeError, ValueError):
        return None

def prompt_expense() -> Optional[Expense]:
    print("\nAdd Expense")
    print("-----------")
    date_str = input("Enter date (YYYY-MM-DD): ").strip()
    if not is_valid_date(date_str):
        print("  ✖ Invalid date format. Please use YYYY-MM-DD.")
        return None

    category = input("Enter category (e.g., Food, Travel): ").strip()
    if not category:
        print("  ✖ Category cannot be empty.")
        return None

    amount_str = input("Enter amount: ").strip()
    amount = sanitize_amount(amount_str)
    if amount is None:
        print("  ✖ Amount must be a non-negative number.")
        return None

    description = input("Enter description: ").strip()
    if not description:
        print("  ✖ Description cannot be empty.")
        return None

    return Expense(date=date_str, category=category, amount=amount, description=description)

def add_expense(expenses: List[Expense]) -> None:
    expense = prompt_expense()
    if expense:
        expenses.append(expense)
        print("  ✓ Expense added.")

def validate_expense_dict(d: Dict) -> Tuple[bool, Optional[str]]:
    # Check keys present
    for k in REQUIRED_FIELDS:
        if k not in d:
            return False, f"Missing field: {k}"
    # Validate types/content
    if not isinstance(d["date"], str) or not is_valid_date(d["date"]):
        return False, "Invalid date format"
    if not isinstance(d["category"], str) or not d["category"].strip():
        return False, "Invalid category"
    try:
        amt = float(d["amount"])
        if amt < 0:
            return False, "Negative amount"
    except (TypeError, ValueError):
        return False, "Non-numeric amount"
    if not isinstance(d["description"], str) or not d["description"].strip():
        return False, "Invalid description"
    return True, None

def view_expenses(expenses: List[Expense]) -> None:
    print("\nYour Expenses")
    print("--------------")
    if not expenses:
        print("  (No expenses recorded yet.)")
        return

    shown = 0
    skipped = 0
    for idx, e in enumerate(expenses, start=1):
        d = asdict(e)
        ok, reason = validate_expense_dict(d)
        if not ok:
            skipped += 1
            print(f"  [Skipped entry #{idx}: {reason}]")
            continue
        print(f"  {idx}. {e.date} | {e.category} | {e.amount:.2f} | {e.description}")
        shown += 1
    print(f"\n  ✓ Displayed: {shown}  •  Skipped invalid: {skipped}")

def input_monthly_budget() -> Optional[float]:
    print("\nSet Monthly Budget")
    print("-------------------")
    value = input("Enter your monthly budget: ").strip()
    amount = sanitize_amount(value)
    if amount is None:
        print("  ✖ Budget must be a non-negative number.")
        return None
    print(f"  ✓ Budget set to {amount:.2f}")
    return amount

def total_expenses(expenses: List[Expense]) -> float:
    return round(sum(e.amount for e in expenses), 2)

def track_budget(expenses: List[Expense], current_budget: Optional[float]) -> Optional[float]:
    # If no budget set, prompt to set one
    if current_budget is None:
        print("  (No budget set yet.)")
        current_budget = input_monthly_budget()
        if current_budget is None:
            return None

    spent = total_expenses(expenses)
    remaining = round(current_budget - spent, 2)
    print("\nBudget Status")
    print("-------------")
    print(f"  Budget:  {current_budget:.2f}")
    print(f"  Spent:   {spent:.2f}")
    if remaining < 0:
        print(f"  ⚠ You have exceeded your budget by {-remaining:.2f}!")
    else:
        print(f"  ✓ You have {remaining:.2f} left for the month.")
    return current_budget

def save_expenses(expenses: List[Expense], csv_file: str = CSV_FILE) -> None:
    with open(csv_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=REQUIRED_FIELDS)
        writer.writeheader()
        for e in expenses:
            writer.writerow(asdict(e))
    print(f"  ✓ Expenses saved to '{csv_file}'.")

def load_expenses(csv_file: str = CSV_FILE) -> List[Expense]:
    expenses: List[Expense] = []
    if not os.path.exists(csv_file):
        # Nothing to load
        return expenses

    with open(csv_file, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ok, _ = validate_expense_dict(row)
            if not ok:
                # Skip invalid rows
                continue
            # Ensure amount is float
            amt = float(row["amount"])
            expenses.append(Expense(
                date=row["date"],
                category=row["category"],
                amount=amt,
                description=row["description"]
            ))
    return expenses

def display_menu() -> None:
    print("\n===== Personal Expense Tracker =====")
    print("1. Add expense")
    print("2. View expenses")
    print("3. Track budget")
    print("4. Save expenses")
    print("5. Exit (save & quit)")

def main():
    # Load existing expenses on start
    expenses = load_expenses(CSV_FILE)
    if expenses:
        print(f"✓ Loaded {len(expenses)} expenses from '{CSV_FILE}'.")
    else:
        print("• No previous expenses found. Starting fresh.")

    monthly_budget: Optional[float] = None

    while True:
        display_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            add_expense(expenses)
        elif choice == "2":
            view_expenses(expenses)
        elif choice == "3":
            monthly_budget = track_budget(expenses, monthly_budget)
        elif choice == "4":
            save_expenses(expenses, CSV_FILE)
        elif choice == "5":
            # Save before exiting
            save_expenses(expenses, CSV_FILE)
            print("Goodbye!")
            break
        else:
            print("✖ Invalid choice. Please select 1-5.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted. Saving and exiting...")
        # Attempt to save current state on Ctrl+C
        try:
            # Might not have 'expenses' in scope here; safe-guard by reloading and saving.
            current = load_expenses(CSV_FILE)
            save_expenses(current, CSV_FILE)
        except Exception:
            pass
        finally:
            print("Bye!")
