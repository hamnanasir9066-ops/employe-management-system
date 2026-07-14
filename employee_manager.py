"""
employee_manager.py

Defines the EmployeeManager class - the central business-logic layer
of the system. It owns the in-memory list of Employee objects and is
responsible for adding, updating, deleting, searching, and sorting
them. It delegates all file I/O to a Storage instance (composition)
and all rule-checking to validation.py functions.

EmployeeManager never touches raw JSON or open() calls directly -
that separation is what makes this class easy to test and easy to
swap out storage backends for in the future.
"""

from typing import List, Optional

from employee import Employee
from storage import Storage
import validation


class EmployeeManager:
    """
    Manages the collection of employees: add, update, delete, search,
    and sort operations, backed by persistent JSON storage.
    """

    def __init__(self, storage: Storage) -> None:
        """
        Initialize the manager with a Storage instance and load
        existing employees from disk.

        Args:
            storage: A Storage object responsible for reading/writing JSON.
        """
        # Composition: EmployeeManager "has-a" Storage, it is not a Storage.
        self._storage = storage
        self._employees: List[Employee] = self._storage.load()

    # ------------------------------------------------------------------
    # Core CRUD operations
    # ------------------------------------------------------------------

    def add_employee(self, id: int, name: str, role: str, salary: float, department: str) -> Employee:
        """
        Validate and add a new employee, then persist the change.

        Args:
            id: Unique employee ID.
            name: Employee name.
            role: Employee role.
            salary: Employee salary.
            department: Employee department.

        Returns:
            The newly created Employee object.

        Raises:
            ValueError: If any field fails validation.
        """
        existing_ids = [emp.id for emp in self._employees]
        validation.validate_employee_data(id, name, role, salary, department, existing_ids)

        new_employee = Employee(id, name, role, salary, department)
        self._employees.append(new_employee)
        self._storage.save(self._employees)
        return new_employee

    def get_all_employees(self) -> List[Employee]:
        """
        Return all employees currently in the system.

        Returns:
            A shallow copy of the internal employee list, so callers
            cannot mutate our internal state directly.
        """
        return list(self._employees)

    def get_all_departments(self) -> List[str]:
        """
        Return all unique department names from the active storage backend.

        Returns:
            A sorted list of department names.
        """
        if hasattr(self._storage, "get_all_departments"):
            return self._storage.get_all_departments()

        departments = {
            employee.department.strip()
            for employee in self._employees
            if employee.department and employee.department.strip()
        }
        return sorted(departments)

    def update_employee(
        self,
        id: int,
        name: Optional[str] = None,
        role: Optional[str] = None,
        salary: Optional[float] = None,
        department: Optional[str] = None,
    ) -> Employee:
        """
        Update one or more fields of an existing employee, identified by ID.
        Only fields that are provided (not None) are updated.

        Args:
            id: ID of the employee to update.
            name: New name, if updating.
            role: New role, if updating.
            salary: New salary, if updating.
            department: New department, if updating.

        Returns:
            The updated Employee object.

        Raises:
            ValueError: If no employee with the given ID exists, or if
                a new field value fails validation.
        """
        employee = self._find_by_id(id)
        if employee is None:
            raise ValueError(f"No employee found with ID {id}.")

        if name is not None:
            validation.validate_name(name)
            employee.name = name

        if role is not None:
            validation.validate_role(role)
            employee.role = role

        if salary is not None:
            validation.validate_salary(salary)
            employee.salary = salary

        if department is not None:
            validation.validate_department(department)
            employee.department = department

        self._storage.save(self._employees)
        return employee

    def delete_employee(self, id: int) -> None:
        """
        Delete an employee by ID.

        Args:
            id: ID of the employee to delete.

        Raises:
            ValueError: If no employee with the given ID exists.
        """
        employee = self._find_by_id(id)
        if employee is None:
            raise ValueError(f"No employee found with ID {id}.")

        self._employees.remove(employee)
        self._storage.save(self._employees)

    # ------------------------------------------------------------------
    # Search operations (queries - do not modify state)
    # ------------------------------------------------------------------

    def search_by_id(self, id: int) -> Optional[Employee]:
        """
        Search for an employee by ID.

        Args:
            id: The ID to search for.

        Returns:
            The matching Employee, or None if not found.
        """
        return self._find_by_id(id)

    def search_by_department(self, department: str) -> List[Employee]:
        """
        Search for all employees belonging to a given department.
        The comparison is case-insensitive for user convenience.

        Args:
            department: The department name to search for.

        Returns:
            A list of matching Employee objects (empty if none found).
        """
        target = department.strip().lower()
        return [emp for emp in self._employees if emp.department.strip().lower() == target]

    # ------------------------------------------------------------------
    # Sorting operations
    # ------------------------------------------------------------------

    def sort_by_salary(self, ascending: bool = True) -> List[Employee]:
        """
        Return employees sorted by salary using the storage backend.

        Args:
            ascending: If True, sort lowest-to-highest; otherwise
                highest-to-lowest.

        Returns:
            A sorted list of Employee objects.
        """
        if hasattr(self._storage, "load_sorted_by_salary"):
            return self._storage.load_sorted_by_salary(ascending=ascending)

        return sorted(self._employees, key=lambda emp: emp.salary, reverse=not ascending)

    def top_n_highest_paid(self, n: int = 3) -> List[Employee]:
        """
        Return the top N highest-paid employees.

        Args:
            n: Number of top employees to return (default 3).

        Returns:
            A list of up to n Employee objects, highest salary first.
        """
        if hasattr(self._storage, "load_top_n_highest_paid"):
            return self._storage.load_top_n_highest_paid(n)

        return self.sort_by_salary(ascending=False)[:n]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _find_by_id(self, id: int) -> Optional[Employee]:
        """
        Internal helper to locate an employee by ID.

        Args:
            id: The ID to search for.

        Returns:
            The matching Employee, or None if not found.
        """
        for employee in self._employees:
            if employee.id == id:
                return employee
        return None
