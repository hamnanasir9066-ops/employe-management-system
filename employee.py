from __future__ import annotations
from typing import Dict, Union

# Type alias for clarity when converting to/from JSON-friendly dicts
EmployeeDict = Dict[str, Union[int, str, float]]


class Employee:
    def __init__(self, id: int, name: str, role: str, salary: float, department: str) -> None:
        self._id = id
        self._name = name
        self._role = role
        self._salary = salary
        self._department = department

    # ------------------------------------------------------------------
    # Properties: controlled access to internal state (Encapsulation)
    # ------------------------------------------------------------------

    @property
    def id(self) -> int:
       
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def role(self) -> str:
        return self._role

    @role.setter
    def role(self, value: str) -> None:
        self._role = value

    @property
    def salary(self) -> float:
        return self._salary

    @salary.setter
    def salary(self, value: float) -> None:
        if value <= 0:
            raise ValueError("Salary must be a positive number.")
        self._salary = value

    @property
    def department(self) -> str:
        return self._department

    @department.setter
    def department(self, value: str) -> None:
        self._department = value

    # ------------------------------------------------------------------
    # Serialization: converting to/from a JSON-friendly dictionary
    # ------------------------------------------------------------------

    def to_dict(self) -> EmployeeDict:
     
        return {
            "id": self._id,
            "name": self._name,
            "role": self._role,
            "salary": self._salary,
            "department": self._department,
        }

    @classmethod
    def from_dict(cls, data: EmployeeDict) -> "Employee":
        return cls(
            id=data["id"],
            name=data["name"],
            role=data["role"],
            salary=data["salary"],
            department=data["department"],
        )

    # ------------------------------------------------------------------
    # Debugging / display helpers
    # ------------------------------------------------------------------

    def __repr__(self) -> str:

        return (
            f"Employee(id={self._id!r}, name={self._name!r}, "
            f"role={self._role!r}, salary={self._salary!r}, "
            f"department={self._department!r})"
        )

    def __str__(self) -> str:

        return (
            f"[{self._id}] {self._name} | {self._role} | "
            f"{self._department} | Salary: {self._salary:,.2f}"
        )
