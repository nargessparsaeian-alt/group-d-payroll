"""main.py - menu loop and program start (no business logic here).

Run:
    pip install -r requirements.txt
    python main.py
Login: admin / Py@12345
"""

import charts
import storage
from models import (EMPLOYEE_TYPES, Company, DuplicateEmployeeError,
                    EmployeeNotFoundError, employee_from_dict)
from ui import ui

USERNAME = "admin"
PASSWORD = "Py@12345"
MAX_ATTEMPTS = 3


def login():
    """Three attempts to log in. Returns True if the login is correct."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        ui.clear_screen()
        ui.show_banner()
        username = ui.ask("Username")
        password = ui.ask("Password", password=True)
        if username == USERNAME and password == PASSWORD:
            return True
        ui.show_error(f"Wrong username or password. Attempts left: {MAX_ATTEMPTS - attempt}")
        ui.pause()
    return False


def save(company):
    """Save employees.csv; a file problem is shown, it does not crash the program."""
    try:
        storage.save_employees(company)
    except OSError as error:
        ui.show_error(f"Could not save employees.csv: {error}")


def add_employee(company):
    kind = ui.ask_choice("Employee type", [name.lower() for name in EMPLOYEE_TYPES])
    employee_class = EMPLOYEE_TYPES[kind.capitalize()]

    data = {"type": kind,
            "emp_id": ui.ask("ID"),
            "name": ui.ask("Name"),
            "department": ui.ask("Department"),
            "base_salary": ui.ask_number("Base salary")}
    data.update(ui.ask_extra_fields(employee_class))

    try:
        company.add(employee_from_dict(data))
    except (ValueError, DuplicateEmployeeError) as error:
        ui.show_error(str(error))
        return
    save(company)
    ui.show_success("Employee added.")


def show_employees(company):
    ui.show_employees(company.employees)


def filter_by_department(company):
    department = ui.ask("Department")
    employees = company.by_department(department)
    if not employees:
        ui.show_warning(f"No employees found in '{department}'.")
        return
    ui.show_employees(employees)


def update_or_remove(company):
    action = ui.ask_choice("Update or remove?", ["update", "remove"])
    emp_id = ui.ask("Employee ID")

    employee = company.find(emp_id)
    if employee is None:
        ui.show_error(f"Employee {emp_id.upper()} was not found.")
        return

    if action == "remove":
        if ui.confirm(f"Remove {employee.name}?"):
            company.remove(employee.emp_id)
            save(company)
            ui.show_success("Employee removed.")
        return

    label = employee.extra_label()              # polymorphism: each type decides
    if label is None:
        ui.show_warning(f"A {employee.role} has nothing to update.")
        return
    employee.update_extra(ui.ask_number(f"New {label.lower()}"))
    save(company)
    ui.show_success(f"{label} updated.")


def show_payroll(company):
    rows = company.payroll()
    ui.show_payroll(rows, company.payroll_total(rows))


def export_payroll(company):
    rows = company.payroll()
    if not rows:
        ui.show_warning("No employees, nothing to export.")
        return
    try:
        path = storage.export_payroll(rows, company.payroll_total(rows))
    except OSError as error:
        ui.show_error(f"Could not write the payroll file: {error}")
        return
    ui.show_success(f"Payroll saved to data/{path.name}")


def show_departments(company):
    ui.show_departments(company.department_report())


def show_chart(company):
    report = company.department_report()
    if not report:
        ui.show_warning("No employees, nothing to draw.")
        return
    ui.show_info("Close the chart window to return to the menu.")
    if not charts.show_department_chart(report):
        ui.show_error("matplotlib is not installed. Run: pip install matplotlib")


def main():
    if not login():
        ui.show_error("Too many failed attempts. Goodbye!")
        return

    company = Company()
    for level, message in storage.load_employees(company):
        (ui.show_error if level == "error" else ui.show_warning)(message)
    ui.pause()

    actions = {"1": add_employee, "2": show_employees, "3": filter_by_department,
               "4": update_or_remove, "5": show_payroll, "6": export_payroll,
               "7": show_departments, "8": show_chart}

    while True:
        ui.clear_screen()
        ui.show_banner()
        ui.show_menu(USERNAME)
        choice = ui.ask_choice("Choice", [str(n) for n in range(1, 10)])

        if choice == "9":
            save(company)
            ui.show_success("Saved. Goodbye!")
            break
        actions[choice](company)
        ui.pause()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        ui.print("\n[yellow]Interrupted. Goodbye![/yellow]")
