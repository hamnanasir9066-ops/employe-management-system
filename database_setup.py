"""
database_setup.py

Setup script to initialize the MySQL database and tables.
Run this once to set up your database before using the application.
"""

import mysql.connector
from mysql.connector import Error
from database_config import DB_CONFIG


def create_database():
    """Create the employee_db database if it doesn't exist."""
    try:
        # Connect to MySQL server without specifying a database
        temp_config = DB_CONFIG.copy()
        temp_config.pop('database', None)
        
        connection = mysql.connector.connect(**temp_config)
        cursor = connection.cursor()

        # Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_CONFIG['database']}")
        print(f"✓ Database '{DB_CONFIG['database']}' created/verified")

        cursor.close()
        connection.close()

    except Error as e:
        print(f"Error creating database: {e}")
        return False

    return True


def create_tables():
    """Create the departments and employees tables for MySQL."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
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

        cursor.execute("""
        INSERT IGNORE INTO departments (name)
        SELECT DISTINCT department
        FROM employees
        WHERE department IS NOT NULL AND TRIM(department) <> ''
        """)

        cursor.execute("""
        UPDATE employees e
        JOIN departments d ON LOWER(TRIM(e.department)) = LOWER(TRIM(d.name))
        SET e.department_id = d.id
        WHERE e.department_id IS NULL OR e.department_id <> d.id
        """)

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
        print("✓ Table 'departments' created/verified")
        print("✓ Department support added to 'employees'")

        cursor.close()
        connection.close()

    except Error as e:
        print(f"Error creating tables: {e}")
        return False

    return True


def test_connection():
    """Test the database connection."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected():
            db_info = connection.get_server_info()
            print(f"✓ Connected to MySQL Server version {db_info}")
            connection.close()
            return True
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return False


def main():
    """Run the complete database setup."""
    print("Starting database setup...\n")

    # Test connection
    print("1. Testing connection...")
    if not test_connection():
        print("❌ Failed to connect to MySQL. Check your credentials in database_config.py")
        return

    # Create database
    print("\n2. Creating database...")
    if not create_database():
        print("❌ Failed to create database")
        return

    # Create tables
    print("\n3. Creating tables...")
    if not create_tables():
        print("❌ Failed to create tables")
        return

    print("\n✓ Database setup completed successfully!")
    print("You can now use SQLStorage in your application.")


if __name__ == "__main__":
    main()
