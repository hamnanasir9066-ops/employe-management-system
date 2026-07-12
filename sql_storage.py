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

    def _ensure_table_exists(self) -> None:
        """
        Create the employees table if it doesn't already exist.
        """
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            create_table_query = """
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(255) NOT NULL,
                role VARCHAR(100) NOT NULL,
                salary DECIMAL(10, 2) NOT NULL,
                department VARCHAR(100) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
            )
            """

            cursor.execute(create_table_query)
            connection.commit()
            print("✓ Database table 'employees' is ready")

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
        employees = []
        try:
            connection = self._get_connection()
            cursor = connection.cursor()

            query = "SELECT id, name, role, salary, department FROM employees ORDER BY id"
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
            INSERT INTO employees (id, name, role, salary, department)
            VALUES (%s, %s, %s, %s, %s)
            """

            for employee in employees:
                cursor.execute(insert_query, (
                    employee.id,
                    employee.name,
                    employee.role,
                    employee.salary,
                    employee.department
                ))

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

            query = """
            INSERT INTO employees (name, role, salary, department)
            VALUES (%s, %s, %s, %s)
            """

            cursor.execute(query, (
                employee.name,
                employee.role,
                employee.salary,
                employee.department
            ))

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

            query = """
            UPDATE employees
            SET name = %s, role = %s, salary = %s, department = %s
            WHERE id = %s
            """

            cursor.execute(query, (
                employee.name,
                employee.role,
                employee.salary,
                employee.department,
                employee.id
            ))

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

            connection.commit()
            return cursor.rowcount > 0

        except Error as e:
            print(f"Error deleting employee: {e}")
            return False
        finally:
            if connection.is_connected():
                cursor.close()
                connection.close()
