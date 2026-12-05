"""storage.py - reading and writing files (all file work is here)."""

import csv
import os
from datetime import datetime
from pathlib import Path

from models import DuplicateEmployeeError, employee_from_dict

DATA_DIR = Path(__file__).parent / "data"      # relative to THIS file, not to the terminal
EMPLOYEES_FILE = DATA_DIR / "employees.csv"

FIELDNAMES = ["type", "emp_id", "name", "department", "base_salary",
              "bonus_percent", "team_size", "overtime_hours", "overtime_rate"]
REQUIRED = ["type", "emp_id", "name", "department", "base_salary"]


def write_csv(path, fieldnames, rows):
    """Write a CSV file safely: write a temp file first, then replace the real one.
    (If the program stops in the middle, the old file is not damaged.)"""
    DATA_DIR.mkdir(exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    with open(temp, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(temp, path)


def load_employees(company, path=EMPLOYEES_FILE):
    """Read employees.csv into the company. Returns a list of (level, message) notes.

    A missing file, a damaged file or a bad row never crashes the program:
    the problem is reported and the program goes on with the good rows.
    """
    notes = []
    try:
        with open(path, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
            if missing:
                notes.append(("error", f"{path.name} is missing columns: {', '.join(missing)}. "
                                       "Starting with empty data."))
                return notes

            for line_number, row in enumerate(reader, start=2):    # line 1 is the header
                row = {key: (value.strip() if isinstance(value, str) else value)
                       for key, value in row.items() if key is not None}
                try:
                    company.add(employee_from_dict(row))
                except (ValueError, TypeError, DuplicateEmployeeError) as error:
                    notes.append(("warning", f"Line {line_number} skipped: {error}"))
    except FileNotFoundError:
        notes.append(("warning", f"{path.name} not found. Starting with empty data."))
    except (OSError, UnicodeDecodeError, csv.Error) as error:
        notes.append(("error", f"Could not read {path.name} ({error}). Starting with empty data."))
    return notes


def save_employees(company, path=EMPLOYEES_FILE):
    """Save all employees to employees.csv (raises OSError if it fails)."""
    write_csv(path, FIELDNAMES, [e.to_dict() for e in company.employees])


def export_payroll(rows, total):
    """Write data/payroll_YYYY_MM.csv for the current month and return its path."""
    path = DATA_DIR / f"payroll_{datetime.now():%Y_%m}.csv"
    fieldnames = ["ID", "Name", "Dept", "Gross", "Tax", "Net"]
    lines = [{"ID": r["id"], "Name": r["name"], "Dept": r["department"],
              "Gross": f"{r['gross']:.2f}", "Tax": f"{r['tax']:.2f}", "Net": f"{r['net']:.2f}"}
             for r in rows]
    lines.append({"ID": "", "Name": "TOTAL", "Dept": "",
                  "Gross": f"{total['gross']:.2f}", "Tax": f"{total['tax']:.2f}",
                  "Net": f"{total['net']:.2f}"})
    write_csv(path, fieldnames, lines)
    return path
