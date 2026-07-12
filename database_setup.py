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
    """Create the employees table."""
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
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
        print("✓ Table 'employees' created/verified")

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
