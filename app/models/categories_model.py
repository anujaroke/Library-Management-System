import mysql.connector
from app.core.database import get_db_connection

def get_all_categories():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM categories")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
