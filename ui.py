"""ui.py - everything built with rich: banner, tables, messages, prompts."""

from rich import box
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel
from rich.prompt import Confirm, Prompt
from rich.table import Table

from models import check_non_negative, check_non_negative_int

ROLE_COLORS = {"Manager": "magenta", "Developer": "cyan", "Intern": "yellow"}


class ConsoleUI:
    """All terminal work. attribute: console (the rich Console)."""

    def __init__(self):
        self.console = Console()

    def print(self, *args, **kwargs):
        self.console.print(*args, **kwargs)

    # ---------- messages ----------

    def show_success(self, message):
        self.console.print(f"[bold green]Success:[/bold green] {escape(message)}")

    def show_warning(self, message):
        self.console.print(f"[yellow]Warning:[/yellow] {escape(message)}")

    def show_error(self, message):
        self.console.print(f"[bold red]Error:[/bold red] {escape(message)}")

    def show_info(self, message):
        self.console.print(f"[cyan]{escape(message)}[/cyan]")

    def clear_screen(self):
        self.console.clear()

    def pause(self):
        self.console.input("\n[dim]Press Enter to continue...[/dim]")

    def show_banner(self):
        self.console.print(Panel.fit(
            "[bold cyan]PAYROLL SYSTEM[/bold cyan]\n[dim]Python Final Project - Group D[/dim]",
            border_style="cyan", box=box.DOUBLE, padding=(1, 6)))

    # ---------- tables ----------

    def show_table(self, title, columns, rows, total_row=None):
        """columns = [(name, justify), ...]; rows = lists of STRINGS (rich needs strings).
        total_row (optional) is shown in bold after a separator line."""
        table = Table(title=title, title_style="bold cyan", box=box.ROUNDED,
                      header_style="bold magenta")
        for name, justify in columns:
            table.add_column(name, justify=justify)
        for row in rows:
            table.add_row(*row)
        if total_row is not None:
            table.add_section()
            table.add_row(*[f"[bold]{cell}[/bold]" if cell else "" for cell in total_row])
        self.console.print(table)

    def show_menu(self, username):
        items = ["Add employee", "Show employees", "Filter by department",
                 "Update / Remove employee", "Payroll", "Export payroll",
                 "Department report", "Chart", "Save and exit"]
        rows = [[str(number), item] for number, item in enumerate(items, 1)]
        self.show_table(f"Main menu - logged in as {escape(username)}",
                        [("No.", "right"), ("Option", "left")], rows)

    def show_employees(self, employees):
        if not employees:
            self.show_warning("No employees to show.")
            return
        rows = []
        for e in employees:
            color = ROLE_COLORS.get(e.role, "white")
            rows.append([escape(e.emp_id), escape(e.name), escape(e.department),
                         f"[{color}]{e.role}[/{color}]", f"{e.base_salary:,.2f}"])
        self.show_table("Employees", [("ID", "right"), ("Name", "left"), ("Dept", "left"),
                                      ("Role", "left"), ("Base", "right")], rows)

    def show_payroll(self, rows, total):
        if not rows:
            self.show_warning("No employees, so there is no payroll.")
            return
        table_rows = [[escape(r["id"]), escape(r["name"]), escape(r["department"]),
                       f"{r['gross']:,.2f}", f"[red]{r['tax']:,.2f}[/red]",
                       f"[green]{r['net']:,.2f}[/green]"] for r in rows]
        total_row = ["", "TOTAL", "", f"{total['gross']:,.2f}",
                     f"{total['tax']:,.2f}", f"{total['net']:,.2f}"]
        self.show_table("Payroll", [("ID", "right"), ("Name", "left"), ("Dept", "left"),
                                    ("Gross", "right"), ("Tax", "right"), ("Net", "right")],
                        table_rows, total_row)

    def show_departments(self, report):
        if not report:
            self.show_warning("No employees, so there is no department report.")
            return
        rows = [[escape(r["department"]), str(r["headcount"]),
                 f"{r['total']:,.2f}", f"{r['average']:,.2f}"] for r in report]
        self.show_table("Departments", [("Dept", "left"), ("Headcount", "right"),
                                        ("Total net", "right"), ("Average net", "right")], rows)

    # ---------- input ----------

    def ask(self, label, password=False):
        return Prompt.ask(f"[bold cyan]{escape(label)}[/bold cyan]", password=password).strip()

    def ask_choice(self, label, choices, default=None):
        return Prompt.ask(f"[bold cyan]{escape(label)}[/bold cyan]", choices=choices, default=default)

    def ask_number(self, label):
        """Ask until the user types a valid non-negative number (text, nan, inf, negative = ask again)."""
        while True:
            try:
                return check_non_negative(self.ask(label), label)
            except ValueError as error:
                self.show_error(str(error))

    def ask_whole_number(self, label):
        while True:
            try:
                return check_non_negative_int(self.ask(label), label)
            except ValueError as error:
                self.show_error(str(error))

    def confirm(self, label):
        return Confirm.ask(f"[bold yellow]{escape(label)}[/bold yellow]", default=False)

    def ask_extra_fields(self, employee_class):
        """Ask for the fields that belong only to this employee type (no if/elif on type)."""
        values = {}
        for key, label, kind in employee_class.extra_fields:
            values[key] = self.ask_whole_number(label) if kind == "int" else self.ask_number(label)
        return values


# one shared object: the whole program uses this
ui = ConsoleUI()
