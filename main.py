"""
main.py

Entry point for the Employee Management System.

This file's only job is "wiring": constructing the Storage,
EmployeeManager, and Menu objects and starting the program.
No business logic, no validation, no file I/O details live here.
"""

from storage import Storage
from employee_manager import EmployeeManager
from menu import Menu


def main() -> None:
    """Construct dependencies and launch the CLI menu loop."""
    storage = Storage("employees.json")
    manager = EmployeeManager(storage)
    menu = Menu(manager)
    menu.run()


if __name__ == "__main__":
    main()
