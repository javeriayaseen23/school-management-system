import pyodbc

# SQL Server Connection Details
# Update SERVER if your local instance name is different (e.g., '.\\SQLEXPRESS')
SERVER = 'localhost'
DATABASE = 'person'
DRIVER = '{ODBC Driver 17 for SQL Server}'

def get_connection():
    """Establish and return a connection to the SQL Server database."""
    try:
        conn_str = f"DRIVER={DRIVER};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;"
        return pyodbc.connect(conn_str)
    except pyodbc.Error as e:
        # Fallback to older SQL Server driver if ODBC Driver 17 is not installed
        try:
            fallback_driver = '{SQL Server}'
            conn_str = f"DRIVER={fallback_driver};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;"
            return pyodbc.connect(conn_str)
        except pyodbc.Error as err:
            print(f"Database connection error: {err}")
            return None

def execute_query(query, params=()):
    """Execute an INSERT, UPDATE, or DELETE query."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return True
        except pyodbc.Error as e:
            print(f"Query execution error: {e}")
            return False
        finally:
            conn.close()
    return False

def fetch_all(query, params=()):
    """Execute a SELECT query and return all results."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [column[0] for column in cursor.description]
            rows = cursor.fetchall()
            # Convert rows to dictionaries for easier access
            results = [dict(zip(columns, row)) for row in rows]
            return results
        except pyodbc.Error as e:
            print(f"Fetch all error: {e}")
            return []
        finally:
            conn.close()
    return []

def fetch_one(query, params=()):
    """Execute a SELECT query and return a single result."""
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            columns = [column[0] for column in cursor.description]
            row = cursor.fetchone()
            if row:
                return dict(zip(columns, row))
            return None
        except pyodbc.Error as e:
            print(f"Fetch one error: {e}")
            return None
        finally:
            conn.close()
    return None

def init_db():
    """Initialize the database tables and default data."""
    tables = [
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='sms_users' AND xtype='U')
        CREATE TABLE sms_users (
            id INT IDENTITY(1,1) PRIMARY KEY,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(50) NOT NULL
        )
        """,
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='students' AND xtype='U')
        CREATE TABLE students (
            id INT IDENTITY(1,1) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            roll_no VARCHAR(50) NOT NULL UNIQUE,
            class_name VARCHAR(50),
            contact VARCHAR(50)
        )
        """,
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='teachers' AND xtype='U')
        CREATE TABLE teachers (
            id INT IDENTITY(1,1) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            subject VARCHAR(100),
            contact VARCHAR(50)
        )
        """,
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='classes' AND xtype='U')
        CREATE TABLE classes (
            id INT IDENTITY(1,1) PRIMARY KEY,
            class_name VARCHAR(50) NOT NULL,
            teacher_id INT FOREIGN KEY REFERENCES teachers(id),
            subject VARCHAR(100)
        )
        """,
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='attendance' AND xtype='U')
        CREATE TABLE attendance (
            id INT IDENTITY(1,1) PRIMARY KEY,
            student_id INT FOREIGN KEY REFERENCES students(id),
            date DATE NOT NULL,
            status VARCHAR(20) NOT NULL
        )
        """,
        """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='fees' AND xtype='U')
        CREATE TABLE fees (
            id INT IDENTITY(1,1) PRIMARY KEY,
            student_id INT FOREIGN KEY REFERENCES students(id),
            amount DECIMAL(10,2) NOT NULL,
            status VARCHAR(20) NOT NULL,
            date_paid DATE
        )
        """
    ]
    
    conn = get_connection()
    if conn:
        try:
            cursor = conn.cursor()
            for t_sql in tables:
                cursor.execute(t_sql)
            conn.commit()
            
            # Check if admin user exists, if not create default admin:admin
            cursor.execute("SELECT COUNT(*) FROM sms_users WHERE username='admin'")
            count = cursor.fetchone()[0]
            if count == 0:
                cursor.execute("INSERT INTO sms_users (username, password) VALUES ('admin', 'admin')")
                conn.commit()
                print("Default admin user created.")
        except pyodbc.Error as e:
            print(f"Error initializing DB: {e}")
        finally:
            conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialization complete.")
