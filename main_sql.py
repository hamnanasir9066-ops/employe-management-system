"""
main_sql.py

Alternative entry point using MySQL database instead of JSON file.
Use this file to run the application with SQL storage.
"""

from sql_storage import SQLStorage
from employee_manager import EmployeeManager
from menu import Menu


def main() -> None:
    """Construct dependencies with SQL storage and launch the CLI menu loop."""
    # Initialize SQL Storage (connects to MySQL)
    storage = SQLStorage()
    
    # Create manager and menu
    manager = EmployeeManager(storage)
    menu = Menu(manager)
    
    print("\n" + "="*50)
    print("Employee Management System - SQL Mode")
    print("="*50 + "\n")
    
    menu.run()


if __name__ == "__main__":
    main()
