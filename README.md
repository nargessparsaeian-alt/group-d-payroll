# Group D - Employee Payroll System

## Team

| Name | Role | GitHub |
|------|------|--------|
| nargess parsaeian | Leader (README, main.py, merging PRs, tag v1.0) | nargessparsaeian-alt |
| nargess parsaeian | Models (models.py) | nargessparsaeian-alt |
| nargess parsaeian | Storage (storage.py, data/) | nargessparsaeian-alt |
| nargess parsaeian | UI (ui.py) | nargessparsaeian-alt |
| nargess parsaeian | Charts and testing (charts.py) | nargessparsaeian-alt |

## Description

A console program that registers company employees (manager, developer, intern),
calculates the monthly salary with a different rule for each role, and creates
payroll and department reports. Data is read from and saved to CSV files.

## How to run

    pip install -r requirements.txt
    python main.py

Login: admin / Py@12345

## Features

- Add employee (the program asks the fields of the chosen type)
- Show all employees, filter by department (not case sensitive)
- Update overtime hours / bonus percent, or remove an employee (with confirmation)
- Monthly payroll table: gross, tax, net and a TOTAL row
- Export payroll to `data/payroll_YYYY_MM.csv` (current month)
- Department report: headcount, total net, average net
- Bar chart of the total net salary of each department
- Damaged or missing files never crash the program

## Salary rules

- Tax is 10% of the gross salary for everyone (written once in `Employee`)
- Developer: gross = base + overtime_hours * overtime_rate
- Manager: gross = base + base * bonus_percent / 100 + team_size * 50
- Intern: gross = base
- net = gross - tax

## Class diagram

    Employee (base class: tax(), net_salary(), to_dict(), from_dict())
     |- Manager   (bonus_percent, team_size)
     |- Developer (overtime_hours, overtime_rate)
     |- Intern    (fixed salary)
    Company (manager class: add, remove, find, by_department, payroll, department_report)
    ConsoleUI (all rich code)

## Data files

- `data/employees.csv` - all employees. Columns: type, emp_id, name, department,
  base_salary, bonus_percent, team_size, overtime_hours, overtime_rate
  (columns of other types are left empty)
- `data/payroll_YYYY_MM.csv` - created by menu option 6

## Credits

Course project. No external data is used.
