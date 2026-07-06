"""
validation.py

Holds all input-validation rules for the Employee Management System.

Design choice: these are plain functions, not a class. Validation
rules are stateless (they don't need to remember anything between
calls), so wrapping them in a class would add ceremony without
benefit. Each function raises a ValueError with a clear, specific
message when a rule is violated ("raise low"), which higher layers
(menu.py) will catch and display to the user ("catch high").
"""

from typing import Iterable


def validate_id(employee_id: int, existing_ids: Iterable[int]) -> None:
    """
    Validate an employee ID.

    Rules:
        - Must be an integer.
        - Must be unique among existing_ids.

    Args:
        employee_id: The ID to validate.
        existing_ids: A collection of IDs already in use.

    Raises:
        ValueError: If the ID is not an integer or is already taken.
    """
    if isinstance(employee_id, bool) or not isinstance(employee_id, int):
        raise ValueError("Employee ID must be an integer.")

    if employee_id in existing_ids:
        raise ValueError(f"Employee ID {employee_id} already exists. IDs must be unique.")


def validate_name(name: str) -> None:
    """
    Validate an employee name.

    Rules:
        - Cannot be empty (or just whitespace).
        - Alphabets and spaces only (allows names like "Ali Khan").

    Args:
        name: The name to validate.

    Raises:
        ValueError: If the name is empty or contains non-alphabetic characters.
    """
    if not name or not name.strip():
        raise ValueError("Name cannot be empty.")

    # Allow letters and spaces only (e.g. "Ali Khan"), reject digits/symbols.
    if not all(char.isalpha() or char.isspace() for char in name):
        raise ValueError("Name must contain alphabets only.")


def validate_role(role: str) -> None:
    """
    Validate an employee role/job title.

    Rules:
        - Cannot be empty.

    Args:
        role: The role to validate.

    Raises:
        ValueError: If the role is empty.
    """
    if not role or not role.strip():
        raise ValueError("Role cannot be empty.")


def validate_salary(salary: float) -> None:
    """
    Validate an employee salary.

    Rules:
        - Must be a number (int or float).
        - Must be positive (greater than zero).

    Args:
        salary: The salary value to validate.

    Raises:
        ValueError: If salary is not numeric or not positive.
    """
    if isinstance(salary, bool) or not isinstance(salary, (int, float)):
        raise ValueError("Salary must be a number.")

    if salary <= 0:
        raise ValueError("Salary must be a positive number.")


def validate_department(department: str) -> None:
    """
    Validate an employee department.

    Rules:
        - Cannot be empty.

    Args:
        department: The department name to validate.

    Raises:
        ValueError: If the department is empty.
    """
    if not department or not department.strip():
        raise ValueError("Department cannot be empty.")


def validate_employee_data(
    employee_id: int,
    name: str,
    role: str,
    salary: float,
    department: str,
    existing_ids: Iterable[int],
) -> None:
    """
    Run all validation rules for a full employee record in one call.

    This is a convenience function so callers (EmployeeManager) don't
    need to call each individual validator manually every time.

    Args:
        employee_id: Employee ID to validate.
        name: Employee name to validate.
        role: Employee role to validate.
        salary: Employee salary to validate.
        department: Employee department to validate.
        existing_ids: IDs already present in the system (for uniqueness check).

    Raises:
        ValueError: If any field fails its validation rule.
    """
    validate_id(employee_id, existing_ids)
    validate_name(name)
    validate_role(role)
    validate_salary(salary)
    validate_department(department)
