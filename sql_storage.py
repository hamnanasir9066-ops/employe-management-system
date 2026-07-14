"""
sql_storage.py

SQL Storage implementation for MySQL database.
Provides the same interface as the JSON Storage class for seamless integration.
"""

import mysql.connector
from mysql.connector import Error
from typing import List
from employee import Employee, EmployeeDict
from database_config import DB_CONFIG


class SQLStorage:
    """
    Handles persistence of employee records to and from a MySQL database.
    Implements the same interface as the JSON Storage class.
    """

    def __init__(self, config: dict = None) -> None:
        """
        Initialize SQLStorage with database configuration.

        Args:
            config: Dictionary with database connection details.
                   Defaults to DB_CONFIG if not provided.
        """
        self.config = config or DB_CONFIG
        self.connection = None
        self._ensure_table_exists()

    def _get_connection(self):
        """
        Establish a connection to the MySQL database.

        Returns:
            A MySQL database connection object.

        Raises:
            Error: If connection to database fails.
        """
        try:
            connection = mysql.connector.connect(**self.config)
            if connection.is_connected():
                return connection
        except Error as e:
            print(f"Error while connecting to MySQL: {e}")
            raise

    def _ensure_department(self, cursor, department_name: str):
        """Create or fetch a department row and return its id."""
        if not department_name or not department_name.strip():
            return None

        normalized_name = department_name.strip()
        cursor.execute("SELECT id FROM departments WHERE LOWER(name) = LOWER(%s)", (normalized_name,))
        row = cursor.fetchone()

        if row:
            return row[0]

        cursor.execute("INSERT INTO departments (name) VALUES (%s)", (normalized_name,))
        return cursor.lastrowid

    def _sync_departments(self, cursor) -> None:
        """Keep the departments table aligned with the current employee department names."""
        cursor.execute("""
        INSERT IGNORE INTO departments (name)
        SELECT DISTINCT TRIM(department) AS name
        FROM employees
        WHERE department IS NOT NULL AND TRIM(department) <> ''
        """)

        cursor.execute("""
        UPDATE employees e
        JOIN departments d ON LOWER(TRIM(e.department)) = LOWER(TRIM(d.name))
        SET e.department_id = d.id
        WHERE e.department_id IS NULL OR e.department_id <> d.id
        """)

    def get_all_departments(self) -> List[str]:
        """Load all department names directly from the MySQL departments table."""
        departments: List[str] = []
        try:
            connection = self._get_connection()
            cursor = connection.cursor()
            cursor.execute("SELECT name FROM departments ORDER BY name")
            rows = cursor.fetchall()
            departments = [row[0] for row in rows if row and row[0]]
        except Error as e:
            print(f"Error loading departments: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

        return departments

    def _ensure_table_exists(self) -> None:
        """
        Create the departments and employees tables if they don't already exist.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS departments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)

            cursor.execute("""
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                role VARCHAR(100) NOT NULL,
                salary DECIMAL(10, 2) NOT NULL,
                department VARCHAR(100) NOT NULL,
                department_id INT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """)

            try:
                cursor.execute("ALTER TABLE employees ADD COLUMN department_id INT NULL")
            except Error as e:
                if "Duplicate column name" not in str(e):
                    raise

            try:
                cursor.execute("ALTER TABLE employees ADD INDEX idx_department_id (department_id)")
            except Error as e:
                if "Duplicate key name" not in str(e) and "already exists" not in str(e):
                    raise

            self._sync_departments(cursor)

            try:
                cursor.execute("""
                ALTER TABLE employees
                ADD CONSTRAINT fk_employees_department
                FOREIGN KEY (department_id) REFERENCES departments(id)
                """)
            except Error as e:
                if "already exists" not in str(e) and "Duplicate key" not in str(e) and "foreign key" not in str(e).lower():
                    raise

            connection.commit()
            print("✓ Database tables 'departments' and 'employees' are ready")

        except Error as e:
            print(f"Error creating table: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    def load(self) -> List[Employee]:
        """
        Load all employees from the MySQL database.

        Returns:
            A list of Employee objects loaded from the database.
        """
        return self._load_employees(order_by="id")

    def _load_employees(self, order_by: str = "id") -> List[Employee]:
        """Load employees from MySQL using an ORDER BY clause."""
        employees = []
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            permitted_columns = {"id", "name", "role", "salary", "department"}
            order_clause = "id"
            parts = order_by.strip().split()

            if len(parts) == 1 and parts[0] in permitted_columns:
                order_clause = parts[0]
            elif len(parts) == 2 and parts[0] in permitted_columns and parts[1].upper() in {"ASC", "DESC"}:
                order_clause = f"{parts[0]} {parts[1].upper()}"

            query = f"SELECT id, name, role, salary, department FROM employees ORDER BY {order_clause}"
            cursor.execute(query)
            rows = cursor.fetchall()

            for row in rows:
                employee = Employee(
                    id=row[0],
                    name=row[1],
                    role=row[2],
                    salary=row[3],
                    department=row[4]
                )
                employees.append(employee)

        except Error as e:
            print(f"Error loading employees: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

        return employees

    def load_sorted_by_salary(self, ascending: bool = True) -> List[Employee]:
        """Load employees from MySQL sorted by salary using ORDER BY."""
        direction = "ASC" if ascending else "DESC"
        return self._load_employees(order_by=f"salary {direction}")

    def load_top_n_highest_paid(self, n: int = 3) -> List[Employee]:
        """Load the top N highest-paid employees from MySQL."""
        employees: List[Employee] = []
        if n <= 0:
            return employees

        try:
            connection = self._get_connection()
            cursor = connection.cursor()
            cursor.execute(
                "SELECT id, name, role, salary, department "
                "FROM employees "
                "ORDER BY salary DESC "
                "LIMIT %s",
                (n,),
            )
            rows = cursor.fetchall()

            for row in rows:
                employee = Employee(
                    id=row[0],
                    name=row[1],
                    role=row[2],
                    salary=row[3],
                    department=row[4],
                )
                employees.append(employee)

        except Error as e:
            print(f"Error loading top {n} employees: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

        return employees

    def save(self, employees: List[Employee]) -> None:
        """
        Save employees to the MySQL database.
        Performs a full sync: deletes all existing records and inserts new ones.

        Args:
            employees: List of Employee objects to save.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            # Clear existing records
            delete_query = "TRUNCATE TABLE employees"
            cursor.execute(delete_query)

            # Insert new records
            insert_query = """
            INSERT INTO employees (id, name, role, salary, department, department_id)
            VALUES (%s, %s, %s, %s, %s, %s)
            """

            for employee in employees:
                department_id = self._ensure_department(cursor, employee.department)
                cursor.execute(insert_query, (
                    employee.id,
                    employee.name,
                    employee.role,
                    employee.salary,
                    employee.department,
                    department_id
                ))

            self._sync_departments(cursor)
            connection.commit()
            print(f"✓ Saved {len(employees)} employees to database")

        except Error as e:
            print(f"Error saving employees: {e}")
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    def add_employee(self, employee: Employee) -> bool:
        """
        Add a single employee to the database.

        Args:
            employee: Employee object to add.

        Returns:
            True if successful, False otherwise.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            department_id = self._ensure_department(cursor, employee.department)

            query = """
            INSERT INTO employees (name, role, salary, department, department_id)
            VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(query, (
                employee.name,
                employee.role,
                employee.salary,
                employee.department,
                department_id
            ))

            self._sync_departments(cursor)
            connection.commit()
            return True

        except Error as e:
            print(f"Error adding employee: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    def update_employee(self, employee: Employee) -> bool:
        """
        Update an existing employee in the database.

        Args:
            employee: Employee object with updated data.

        Returns:
            True if successful, False otherwise.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            department_id = self._ensure_department(cursor, employee.department)

            query = """
            UPDATE employees
            SET name = %s, role = %s, salary = %s, department = %s, department_id = %s
            WHERE id = %s
            """

            cursor.execute(query, (
                employee.name,
                employee.role,
                employee.salary,
                employee.department,
                department_id,
                employee.id
            ))

            self._sync_departments(cursor)
            connection.commit()
            return cursor.rowcount > 0

        except Error as e:
            print(f"Error updating employee: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()

    def delete_employee(self, employee_id: int) -> bool:
        """
        Delete an employee from the database.

        Args:
            employee_id: ID of the employee to delete.

        Returns:
            True if successful, False otherwise.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            query = "DELETE FROM employees WHERE id = %s"
            cursor.execute(query, (employee_id,))

            self._sync_departments(cursor)
            connection.commit()
            return cursor.rowcount > 0

        except Error as e:
            print(f"Error deleting employee: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
