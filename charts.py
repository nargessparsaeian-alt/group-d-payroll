"""charts.py - matplotlib charts."""


def show_department_chart(report):
    """Bar chart: total net salary of each department. Returns False if it cannot draw."""
    try:
        import matplotlib.pyplot as plt     # imported here so the program starts fast
    except ImportError:
        return False

    names = [row["department"] for row in report]
    totals = [row["total"] for row in report]

    plt.figure(figsize=(7, 5))
    bars = plt.bar(names, totals, color="steelblue")
    plt.bar_label(bars, fmt="%.0f")
    plt.title("Total net salary by department")
    plt.xlabel("Department")
    plt.ylabel("Total net salary")
    plt.tight_layout()
    plt.show()
    return True
