"""
menu.py

Defines the Menu class - the CLI's view/controller layer. It displays
options, collects input via utils.py helpers, and calls methods on
EmployeeManager / Analysis. It contains zero business logic itself:
if a rule is violated, the lower layers raise a ValueError, and this
is the outermost layer that catches it and shows a friendly message
("raise low, catch high").
"""

from employee_manager import EmployeeManager
from analysis import Analysis
import utils


class Menu:
    """
    Drives the interactive command-line menu for the Employee
    Management System.
    """

    def __init__(self, manager: EmployeeManager) -> None:
        """
        Initialize the menu with an EmployeeManager instance.

        Args:
            manager: The EmployeeManager used to perform all operations.
        """
        self._manager = manager

    def run(self) -> None:
        """Main loop: display the menu and dispatch to handlers until exit."""
        actions = {
            "1": self._add_employee,
            "2": self._view_employees,
            "3": self._update_employee,
            "4": self._delete_employee,
            "5": self._search_employee,
            "6": self._department_analysis,
            "7": self._sort_employees,
            "8": self._view_departments,
            "9": self._top_highest_paid,
            "10": self._exit_app,
        }

        while True:
            self._display_menu()
            choice = input("Enter your choice: ").strip()

            if choice == "10":
                self._exit_app()
                break

            action = actions.get(choice)
            if action is None:
                print("Invalid choice. Please select a valid option.\n")
                continue

            try:
                action()
            except ValueError as error:
                # Validation errors and business-rule violations land here.
                print(f"Error: {error}")
            except OSError as error:
                # File save/load problems land here.
                print(f"Storage error: {error}")
            except Exception as error:  # noqa: BLE001 - final safety net
                # Catch-all so an unexpected bug never crashes the whole app.
                print(f"Unexpected error: {error}")

            print()  # spacing before returning to the menu

    # ------------------------------------------------------------------
    # Display helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _display_menu() -> None:
        utils.print_divider()
        print("Employee Management System")
        utils.print_divider()
        print("1. Add Employee")
        print("2. View Employees")
        print("3. Update Employee")
        print("4. Delete Employee")
        print("5. Search Employee")
        print("6. Department Analysis")
        print("7. Sort Employees")
        print("8. View Departments")
        print("9. Top 3 Highest Paid")
        print("10. Exit")
        utils.print_divider()

    # ------------------------------------------------------------------
    # Option handlers
    # ------------------------------------------------------------------

    def _add_employee(self) -> None:
        print("\n-- Add Employee --")
        id = utils.prompt_int("Employee ID: ")
        name = utils.prompt_nonempty("Name: ")
        role = utils.prompt_nonempty("Role: ")
        salary = utils.prompt_float("Salary: ")
        department = utils.prompt_nonempty("Department: ")

        employee = self._manager.add_employee(id, name, role, salary, department)
        print(f"Added successfully: {employee}")

    def _view_employees(self) -> None:
        print("\n-- All Employees --")
        employees = self._manager.get_all_employees()
        if not employees:
            print("No employees found.")
            return
        for employee in employees:
            print(employee)

    def _update_employee(self) -> None:
        print("\n-- Update Employee --")
        id = utils.prompt_int("Enter the ID of the employee to update: ")

        print("Leave a field blank to keep its current value.")
        name = input("New Name: ").strip() or None
        role = input("New Role: ").strip() or None
        salary_raw = input("New Salary: ").strip()
        department = input("New Department: ").strip() or None

        salary = float(salary_raw) if salary_raw else None

        employee = self._manager.update_employee(
            id, name=name, role=role, salary=salary, department=department
        )
        print(f"Updated successfully: {employee}")

    def _delete_employee(self) -> None:
        print("\n-- Delete Employee --")
        id = utils.prompt_int("Enter the ID of the employee to delete: ")
        self._manager.delete_employee(id)
        print(f"Employee {id} deleted successfully.")

    def _search_employee(self) -> None:
        print("\n-- Search Employee --")
        print("1. Search by ID")
        print("2. Search by Department")
        sub_choice = input("Choose search type: ").strip()

        if sub_choice == "1":
            id = utils.prompt_int("Enter Employee ID: ")
            employee = self._manager.search_by_id(id)
            print(employee if employee else "No employee found with that ID.")
        elif sub_choice == "2":
            department = utils.prompt_nonempty("Enter Department: ")
            results = self._manager.search_by_department(department)
            if not results:
                print("No employees found in that department.")
            for employee in results:
                print(employee)
        else:
            print("Invalid search type selected.")

    def _department_analysis(self) -> None:
        print("\n-- Department Analysis --")
        analysis = Analysis(self._manager.get_all_employees())
        print(analysis.generate_report_text())

    def _view_departments(self) -> None:
        print("\n-- Departments --")
        departments = self._manager.get_all_departments()
        if not departments:
            print("No departments found.")
            return
        for department in departments:
            print(f"- {department}")

    def _sort_employees(self) -> None:
        print("\n-- Sort Employees by Salary --")
        print("1. Ascending")
        print("2. Descending")
        sub_choice = input("Choose sort order: ").strip()

        ascending = sub_choice != "2"
        for employee in self._manager.sort_by_salary(ascending=ascending):
            print(employee)

    def _top_highest_paid(self) -> None:
        print("\n-- Top 3 Highest Paid Employees --")
        for employee in self._manager.top_n_highest_paid(3):
            print(employee)

    @staticmethod
    def _exit_app() -> None:
        print("Goodbye!")
