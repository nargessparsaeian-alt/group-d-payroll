"""models.py - all classes of the payroll system.

Employee (base class)
  |- Manager
  |- Developer
  |- Intern
Company (manager class that holds the list of employees)
"""

import math

TAX_RATE = 0.10          # tax is 10% of the gross salary for every employee
TEAM_MEMBER_PAY = 50     # a manager gets 50 for each team member


# ---------- custom errors ----------

class DuplicateEmployeeError(Exception):
    """Raised when an employee id already exists."""


class EmployeeNotFoundError(Exception):
    """Raised when an employee id does not exist."""


# ---------- validation helpers (used by the properties) ----------

def clean_text(value, label):
    """Return the text without extra spaces; an empty text is not allowed."""
    text = "" if value is None else str(value).strip()
    if not text:
        raise ValueError(f"{label} cannot be empty")
    return text


def check_non_negative(value, label):
    """Convert value to float. Text, nan, inf and negative numbers raise ValueError."""
    if isinstance(value, bool):
        raise ValueError(f"{label} must be a number")
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{label} must be a number") from None
    if not math.isfinite(number):          # float("nan") and float("inf") are valid floats!
        raise ValueError(f"{label} must be a normal number")
    if number < 0:
        raise ValueError(f"{label} cannot be negative")
    return number


def check_non_negative_int(value, label):
    """Same as check_non_negative but the number must also be a whole number."""
    number = check_non_negative(value, label)
    if number != int(number):
        raise ValueError(f"{label} must be a whole number")
    return int(number)


# ---------- employee classes ----------

class Employee:
    """Base class: shared data and the shared tax logic.

    Children override calculate_salary() (gross salary). tax() and net_salary()
    are written only here and reused by every child.
    """

    # extra fields of each type: (key in dict/csv, label for the user, "float" or "int")
    extra_fields = []

    def __init__(self, emp_id, name, department, base_salary):
        self.emp_id = clean_text(emp_id, "ID").upper()
        self.name = clean_text(name, "Name")
        self.department = clean_text(department, "Department")
        self.base_salary = base_salary           # goes through the property below

    @property
    def base_salary(self):
        return self._base_salary

    @base_salary.setter
    def base_salary(self, value):
        self._base_salary = check_non_negative(value, "Base salary")

    @property
    def role(self):
        """Role name = class name (Manager, Developer, Intern)."""
        return self.__class__.__name__

    def calculate_salary(self):
        """Gross salary. Every child class must override this."""
        raise NotImplementedError("Child classes must implement calculate_salary()")

    def tax(self):
        """Shared logic: 10% of the gross salary."""
        return self.calculate_salary() * TAX_RATE

    def net_salary(self):
        """Gross salary minus tax."""
        return self.calculate_salary() - self.tax()

    def extra_label(self):
        """Name of the field that option 'Update' can change (None = nothing to edit)."""
        return None

    def update_extra(self, value):
        """Change the editable field. Children that have one override this."""
        raise ValueError(f"{self.role} has no field to update")

    def to_dict(self):
        return {"type": self.role, "emp_id": self.emp_id, "name": self.name,
                "department": self.department, "base_salary": self.base_salary}

    @classmethod
    def from_dict(cls, data):
        """Build an object from a dict / CSV row. Empty extra values become 0."""
        extras = {key: (data.get(key) or 0) for key, _, _ in cls.extra_fields}
        return cls(data.get("emp_id"), data.get("name"), data.get("department"),
                   data.get("base_salary"), **extras)

    def __str__(self):
        return f"{self.emp_id} {self.name} ({self.department}, {self.role}) gross={self.calculate_salary():.2f}"

    def __repr__(self):
        return f"{self.role}({self.emp_id!r}, {self.name!r}, {self.department!r}, {self.base_salary})"


class Manager(Employee):
    """Gross = base + base * bonus_percent / 100 + team_size * 50."""

    extra_fields = [("bonus_percent", "Bonus percent", "float"),
                    ("team_size", "Team size", "int")]

    def __init__(self, emp_id, name, department, base_salary, bonus_percent, team_size):
        super().__init__(emp_id, name, department, base_salary)
        self.bonus_percent = bonus_percent
        self.team_size = team_size

    @property
    def bonus_percent(self):
        return self._bonus_percent

    @bonus_percent.setter
    def bonus_percent(self, value):
        self._bonus_percent = check_non_negative(value, "Bonus percent")

    @property
    def team_size(self):
        return self._team_size

    @team_size.setter
    def team_size(self, value):
        self._team_size = check_non_negative_int(value, "Team size")

    def calculate_salary(self):                   # override
        bonus = self.base_salary * self.bonus_percent / 100
        return self.base_salary + bonus + self.team_size * TEAM_MEMBER_PAY

    def extra_label(self):
        return "Bonus percent"

    def update_extra(self, value):
        self.bonus_percent = value

    def to_dict(self):
        data = super().to_dict()                  # reuse the parent's dict
        data["bonus_percent"] = self.bonus_percent
        data["team_size"] = self.team_size
        return data


class Developer(Employee):
    """Gross = base + overtime_hours * overtime_rate."""

    extra_fields = [("overtime_hours", "Overtime hours", "float"),
                    ("overtime_rate", "Overtime rate", "float")]

    def __init__(self, emp_id, name, department, base_salary, overtime_hours, overtime_rate):
        super().__init__(emp_id, name, department, base_salary)
        self.overtime_hours = overtime_hours
        self.overtime_rate = overtime_rate

    @property
    def overtime_hours(self):
        return self._overtime_hours

    @overtime_hours.setter
    def overtime_hours(self, value):
        self._overtime_hours = check_non_negative(value, "Overtime hours")

    @property
    def overtime_rate(self):
        return self._overtime_rate

    @overtime_rate.setter
    def overtime_rate(self, value):
        self._overtime_rate = check_non_negative(value, "Overtime rate")

    def calculate_salary(self):                   # override
        return self.base_salary + self.overtime_hours * self.overtime_rate

    def extra_label(self):
        return "Overtime hours"

    def update_extra(self, value):
        self.overtime_hours = value

    def to_dict(self):
        data = super().to_dict()
        data["overtime_hours"] = self.overtime_hours
        data["overtime_rate"] = self.overtime_rate
        return data


class Intern(Employee):
    """Gross = base salary (fixed)."""

    def calculate_salary(self):                   # override
        return self.base_salary


# type name -> class (the factory below decides with this dict, not with a long if/elif)
EMPLOYEE_TYPES = {"Manager": Manager, "Developer": Developer, "Intern": Intern}


def employee_from_dict(data):
    """Factory: build the right object from a dict / CSV row (by its 'type')."""
    kind = str(data.get("type") or "").strip().capitalize()
    employee_class = EMPLOYEE_TYPES.get(kind)
    if employee_class is None:
        raise ValueError(f"Unknown employee type: '{kind}'")
    return employee_class.from_dict(data)


# ---------- manager class ----------

class Company:
    """Holds the list of employees and runs the main logic.

    attribute: employees (list of Employee objects)
    """

    def __init__(self):
        self.employees = []

    def find(self, emp_id):
        """Return the employee with this id (not case sensitive) or None."""
        key = str(emp_id).strip().upper()
        for employee in self.employees:
            if employee.emp_id == key:
                return employee
        return None

    def add(self, employee):
        if self.find(employee.emp_id) is not None:
            raise DuplicateEmployeeError(f"Employee id {employee.emp_id} already exists")
        self.employees.append(employee)

    def remove(self, emp_id):
        employee = self.find(emp_id)
        if employee is None:
            raise EmployeeNotFoundError(f"Employee {str(emp_id).strip().upper()} was not found")
        self.employees.remove(employee)

    def by_department(self, department):
        """Employees of one department (not case sensitive)."""
        key = str(department).strip().lower()
        return [e for e in self.employees if e.department.lower() == key]

    def payroll(self):
        """One dict per employee with gross, tax and net rounded to 2 decimals."""
        rows = []
        for employee in self.employees:                  # polymorphism: same call, different result
            gross = round(employee.calculate_salary(), 2)
            tax = round(employee.tax(), 2)
            rows.append({"id": employee.emp_id, "name": employee.name,
                         "department": employee.department,
                         "gross": gross, "tax": tax, "net": round(gross - tax, 2)})
        return rows

    def payroll_total(self, rows):
        """Sum of gross, tax and net of the given payroll rows."""
        return {"gross": round(sum(r["gross"] for r in rows), 2),
                "tax": round(sum(r["tax"] for r in rows), 2),
                "net": round(sum(r["net"] for r in rows), 2)}

    def department_report(self):
        """Headcount, total net and average net per department (sorted by name)."""
        groups = {}
        for row in self.payroll():
            key = row["department"].lower()          # 'it' and 'IT' are the same department
            if key not in groups:
                groups[key] = {"department": row["department"], "headcount": 0, "total": 0.0}
            groups[key]["headcount"] += 1
            groups[key]["total"] += row["net"]

        report = []
        for group in sorted(groups.values(), key=lambda g: g["department"].lower()):
            group["total"] = round(group["total"], 2)
            group["average"] = round(group["total"] / group["headcount"], 2)
            report.append(group)
        return report
