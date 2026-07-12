"""
SETUP_GUIDE.md

Complete guide to set up and use SQL connector with the Employee Management System.
"""

# SQL Connector Setup Guide for Employee Management System

## Step 1: Install MySQL Connector

```bash
pip install -r requirements.txt
```

Or install directly:
```bash
pip install mysql-connector-python==8.2.0
```

## Step 2: Configure Database Connection

Edit `database_config.py` and update your MySQL credentials:

```python
DB_CONFIG = {
    "host": "localhost",           # Your MySQL server
    "user": "root",                # Your username
    "password": "your_password",   # Your password
    "database": "employee_db",     # Database name
    "port": 3306,                  # MySQL port
}
```

## Step 3: Initialize Database

Run the setup script to create database and tables:

```bash
python database_setup.py
```

Expected output:
```
Starting database setup...

1. Testing connection...
✓ Connected to MySQL Server version 8.0.x

2. Creating database...
✓ Database 'employee_db' created/verified

3. Creating tables...
✓ Table 'employees' created/verified

✓ Database setup completed successfully!
```

## Step 4: Run the Application with SQL Storage

Use `main_sql.py` instead of `main.py`:

```bash
python main_sql.py
```

## Architecture

### File Overview

| File | Purpose |
|------|---------|
| `database_config.py` | Database connection configuration |
| `sql_storage.py` | SQL Storage class (MySQL implementation) |
| `database_setup.py` | Database initialization script |
| `main_sql.py` | Application entry point with SQL storage |
| `main.py` | Original JSON-based entry point |

### Key Design

- **SQLStorage** implements the same interface as **Storage** (JSON version)
- Seamless swap: Change import in `main.py` or use `main_sql.py`
- Original JSON storage remains untouched for backwards compatibility

### Database Schema

```sql
CREATE TABLE employees (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    role VARCHAR(100) NOT NULL,
    salary DECIMAL(10, 2) NOT NULL,
    department VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
)
```

## Usage Examples

### Using SQL Storage Directly

```python
from sql_storage import SQLStorage
from employee_manager import EmployeeManager

# Initialize with SQL
storage = SQLStorage()
manager = EmployeeManager(storage)

# Use as normal
manager.add_employee("John Doe", "Engineer", 50000, "IT")
```

### Switching Between Storage Types

**JSON (original):**
```bash
python main.py
```

**SQL (new):**
```bash
python main_sql.py
```

## Troubleshooting

### Connection Error

```
Error while connecting to MySQL: (2003, "Can't connect to MySQL server")
```

- Verify MySQL server is running
- Check host, user, password in `database_config.py`
- Ensure port 3306 is accessible

### Authentication Error

```
Error while connecting to MySQL: (1045, "Access denied for user")
```

- Verify username and password in `database_config.py`
- Check MySQL user permissions

### Table Already Exists

The script safely handles this - it won't raise an error. Tables are only created if they don't exist.

## Advanced: Migrate from JSON to SQL

If you want to migrate existing data from JSON to SQL:

```python
from storage import Storage  # JSON storage
from sql_storage import SQLStorage

# Load from JSON
json_storage = Storage("employees.json")
employees = json_storage.load()

# Save to SQL
sql_storage = SQLStorage()
sql_storage.save(employees)

print(f"Migrated {len(employees)} employees to MySQL")
```

## Additional SQL Methods

SQLStorage includes additional methods not in the JSON version:

```python
storage = SQLStorage()

# Add single employee (with auto ID)
storage.add_employee(employee_obj)

# Update specific employee
storage.update_employee(employee_obj)

# Delete specific employee
storage.delete_employee(employee_id)
```

## Notes

- Auto-increment ID: When adding employees via `add_employee()`, the database assigns the ID
- Timestamps: `created_at` and `updated_at` are managed automatically
- Connection pooling: Each operation opens/closes a fresh connection (can be optimized later)
- Thread-safe: Consider adding connection pooling for multi-threaded scenarios

---

**Next Steps:** Run `python database_setup.py`, then `python main_sql.py` to start!
