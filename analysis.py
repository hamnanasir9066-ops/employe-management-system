"""
analysis.py

Defines the Analysis class, responsible for computing department-level
statistics from a list of Employee objects: employee counts, average
salary, total salary expenditure, and the highest-paying department.

Analysis is strictly read-only (a "query" in Command-Query Separation
terms) - it never modifies the employees it is given. It receives data
from EmployeeManager rather than reading files itself, keeping it
decoupled from storage concerns entirely.
"""

from dataclasses import dataclass
from typing import Dict, List

from employee import Employee


@dataclass
class DepartmentStats:
    """
    Simple data container for a single department's statistics.

    Using a dataclass here (instead of a plain dict) gives us typed,
    named fields - e.g. stats.average_salary instead of stats["average_salary"],
    which is safer and more readable.
    """
    department: str
    employee_count: int
    total_salary: float
    average_salary: float


class Analysis:
    """
    Computes department-wise statistics over a collection of employees.
    """

    def __init__(self, employees: List[Employee]) -> None:
        """
        Initialize Analysis with the employees to analyze.

        Args:
            employees: The list of Employee objects to analyze.
        """
        self._employees = employees

    def department_stats(self) -> Dict[str, DepartmentStats]:
        """
        Compute statistics for every department present in the data.

        Returns:
            A dictionary mapping department name -> DepartmentStats.
        """
        grouped: Dict[str, List[Employee]] = {}
        for employee in self._employees:
            grouped.setdefault(employee.department, []).append(employee)

        stats: Dict[str, DepartmentStats] = {}
        for department, members in grouped.items():
            total = sum(emp.salary for emp in members)
            count = len(members)
            average = total / count if count else 0.0
            stats[department] = DepartmentStats(
                department=department,
                employee_count=count,
                total_salary=total,
                average_salary=average,
            )
        return stats

    def highest_paying_department(self) -> str:
        """
        Determine which department has the highest average salary.

        Returns:
            The name of the highest-paying department.

        Raises:
            ValueError: If there are no employees to analyze.
        """
        stats = self.department_stats()
        if not stats:
            raise ValueError("No employee data available to analyze.")

        return max(stats.values(), key=lambda s: s.average_salary).department

    def generate_report_text(self) -> str:
        """
        Build a formatted, human-readable department report string,
        suitable for printing to the console or exporting to a file.

        Returns:
            The full report as a single string.
        """
        stats = self.department_stats()

        if not stats:
            return "No employee data available to generate a report."

        lines = ["Department Report", "=" * 40]
        for dept_stats in stats.values():
            lines.append("")
            lines.append(dept_stats.department)
            lines.append(f"Employees      : {dept_stats.employee_count}")
            lines.append(f"Average Salary : {dept_stats.average_salary:,.2f}")
            lines.append(f"Total Salary   : {dept_stats.total_salary:,.2f}")

        lines.append("")
        lines.append("-" * 40)
        lines.append(f"Highest Paying Department: {self.highest_paying_department()}")

        return "\n".join(lines)
