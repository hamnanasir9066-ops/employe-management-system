# Employee Management System (CLI)

A modular, object-oriented, CLI-based Employee Management System built
in pure Python with JSON file persistence.

## Features

- Add, view, update, and delete employees
- Search employees by ID or department
- Department analysis: employee counts, average salary, total salary
  expenditure, and highest-paying department
- Sort employees by salary (ascending/descending)
- View top 3 highest-paid employees
- Input validation and exception handling throughout
- Data persisted to `employees.json`

## Project Structure

```
EmployeeManagementSystem/
│
├── main.py               # Entry point - wires dependencies together
├── menu.py                # CLI menu / user interaction layer
├── employee.py             # Employee data model (OOP class)
├── employee_manager.py      # Business logic: add/update/delete/search/sort
├── storage.py               # JSON file read/write only
├── validation.py             # Standalone input validation functions
├── analysis.py                # Department-level statistics
├── utils.py                    # Small reusable input/display helpers
├── employees.json                # Persisted employee data
└── README.md
```

## Architecture Overview

Each file has a single, clear responsibility (Single Responsibility
Principle):

| Layer | Responsibility |
|---|---|
| `employee.py` | Represents one employee (data + self-integrity checks) |
| `validation.py` | Stateless rule-checking functions |
| `storage.py` | Reading/writing JSON, nothing else |
| `employee_manager.py` | Business logic; composes a `Storage` internally |
| `analysis.py` | Read-only statistics over employee data |
| `menu.py` | Console I/O only; no business rules |
| `main.py` | Wires everything together and starts the app |

Data flows one direction: **menu → manager → (validation / storage) → employee objects**,
and **analysis** reads from the manager's data without ever modifying it.

## How to Run

```bash
python main.py
```

Requires Python 3.9+ (uses standard library only - no external
dependencies).

## Data Format

Employees are stored in `employees.json` as a list of objects:

```json
[
  {
    "id": 101,
    "name": "Ali",
    "role": "Python Developer",
    "salary": 75000,
    "department": "IT"
  }
]
```

## Validation Rules

| Field | Rule |
|---|---|
| ID | Required, unique, integer |
| Name | Non-empty, alphabets and spaces only |
| Role | Non-empty |
| Salary | Positive number |
| Department | Non-empty |

## OOP Concepts Applied

- **Encapsulation**: `Employee` protects its fields behind properties
  (e.g. `salary` cannot be set to a non-positive value; `id` is
  read-only after creation).
- **Abstraction**: Callers of `EmployeeManager` don't need to know
  *how* data is stored or validated - they just call methods like
  `add_employee(...)`.
- **Classes & Objects**: `Employee`, `EmployeeManager`, `Storage`,
  `Analysis`, and `Menu` are all distinct classes, each instantiated
  as objects that collaborate.
- **Composition**: `EmployeeManager` *has a* `Storage` object rather
  than inheriting from it - a "has-a" relationship reflecting that
  managing employees and reading/writing files are different concerns.
- **Single Responsibility Principle**: every module/class has exactly
  one reason to change (e.g. switching databases only touches
  `storage.py`).
- **Command-Query Separation**: methods that change state (add/update/delete)
  are kept separate from methods that only read state (search/sort/analysis).

## Exception Handling Strategy

Validation and storage errors are raised as specific exceptions
(`ValueError`, `OSError`) close to where they occur ("raise low").
`menu.py` is the single place that catches them and prints a friendly
message ("catch high"), so the program never crashes on bad input or
a storage hiccup.
