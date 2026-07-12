"""
database_config.py

Configuration settings for MySQL database connection.
Update these values with your actual database credentials.
"""

# MySQL Database Configuration
DB_CONFIG = {
    "host": "localhost",        # Your MySQL server host
    "user": "root",             # Your MySQL username
    "password": "12345", # Your MySQL password
    "database": "employee_db",  # Database name
    "port": 3306,               # MySQL port (default: 3306)
    "use_pure": True,           # Use pure Python implementation
}

# Alternative connection string format (if needed)
CONNECTION_STRING = f"mysql+pymysql://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['database']}"
