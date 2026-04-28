import sys
import os

sys.path.append(os.path.abspath('.'))
from database.db_manager import fetch_all, execute_query, fetch_one, get_connection

def debug():
    # Show tables
    tables = fetch_all("SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_TYPE='BASE TABLE'")
    print("TABLES:", [t['TABLE_NAME'] for t in tables])
    
    # Try querying sms_users
    try:
        res = fetch_all("SELECT * FROM sms_users")
        print("sms_users works:", res)
    except Exception as e:
        print("sms_users error:", e)
        
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, username FROM sms_users WHERE username='admin' AND password='123'")
        print(cursor.fetchall())
    except Exception as e:
        print("Error on raw execute:", e)

if __name__ == '__main__':
    debug()
