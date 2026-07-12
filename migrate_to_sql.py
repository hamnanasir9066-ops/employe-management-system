"""
migrate_to_sql.py

Helper script to migrate employee data from JSON to MySQL database.
Run this to transfer existing employee data to SQL database.
"""

from storage import Storage
from sql_storage import SQLStorage
from database_config import DB_CONFIG


def migrate_json_to_sql():
    """
    Migrate all employee data from JSON file to SQL database.
    """
    print("Starting migration from JSON to MySQL...\n")

    try:
        # Load from JSON
        print("1. Loading employees from JSON...")
        json_storage = Storage("employees.json")
        employees = json_storage.load()

        if not employees:
            print("   ⚠ No employees found in JSON file")
            return

        print(f"   ✓ Loaded {len(employees)} employees from JSON")

        # Initialize SQL storage
        print("\n2. Initializing SQL storage...")
        sql_storage = SQLStorage()
        print("   ✓ Connected to database")

        # Save to SQL
        print("\n3. Saving to database...")
        sql_storage.save(employees)

        print("\n" + "="*50)
        print("✓ Migration completed successfully!")
        print(f"  {len(employees)} employees migrated to MySQL")
        print("="*50)
        print("\nYou can now run: python main_sql.py")

    except Exception as e:
        print(f"\n❌ Migration failed: {e}")
        print("Make sure:")
        print("  - MySQL server is running")
        print("  - Database credentials are correct in database_config.py")
        print("  - database_setup.py has been run successfully")


if __name__ == "__main__":
    migrate_json_to_sql()
