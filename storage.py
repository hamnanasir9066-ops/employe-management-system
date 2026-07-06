"""
storage.py

Defines the Storage class, whose only responsibility is reading
employee data from a JSON file and writing employee data back to it.

No business logic (adding/updating/searching) belongs here - that is
EmployeeManager's job. Storage only knows how to talk to disk. This
separation means if we ever switch from JSON to a database or an API,
only this file needs to change.
"""

import json
import os
from typing import List

from employee import Employee, EmployeeDict


class Storage:
    """
    Handles persistence of employee records to and from a JSON file.
    """

    def __init__(self, file_path: str = "employees.json") -> None:
        """
        Initialize Storage with the path to the JSON data file.

        Args:
            file_path: Path to the JSON file used for persistence.
        """
        self._file_path = file_path

    def load(self) -> List[Employee]:
        """
        Load employees from the JSON file into a list of Employee objects.

        If the file does not exist, an empty list is returned (treated
        as "no employees yet" rather than an error - a fresh install
        should not crash the program).

        If the file exists but contains corrupted/invalid JSON, the
        error is caught and reported, and an empty list is returned so
        the program can still start.

        Returns:
            A list of Employee objects loaded from disk.
        """
        if not os.path.exists(self._file_path):
            return []

        try:
            with open(self._file_path, "r", encoding="utf-8") as file:
                raw_data = json.load(file)
        except json.JSONDecodeError:
            print(
                f"Warning: '{self._file_path}' contains invalid JSON. "
                "Starting with an empty employee list."
            )
            return []
        except OSError as error:
            print(f"Warning: Could not read '{self._file_path}' ({error}). "
                  "Starting with an empty employee list.")
            return []

        employees: List[Employee] = []
        for record in raw_data:
            try:
                employees.append(Employee.from_dict(record))
            except (KeyError, TypeError) as error:
                print(f"Warning: Skipping malformed record {record} ({error}).")

        return employees

    def save(self, employees: List[Employee]) -> None:
        """
        Save a list of Employee objects to the JSON file, overwriting
        any existing content.

        Args:
            employees: The list of Employee objects to persist.

        Raises:
            OSError: If the file cannot be written (e.g. permissions issue).
        """
        data: List[EmployeeDict] = [employee.to_dict() for employee in employees]

        try:
            with open(self._file_path, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
        except OSError as error:
            # Re-raise with a clearer message; the caller (EmployeeManager)
            # decides how to surface this to the user.
            raise OSError(f"Failed to save data to '{self._file_path}': {error}") from error
