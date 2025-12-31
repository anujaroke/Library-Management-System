import mysql.connector
from app.core.database import get_db_connection

def get_all_members(search_keyword=None):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT * FROM members"
        params = []
        if search_keyword:
            query += " WHERE name LIKE %s OR email LIKE %s"
            params = [f"%{search_keyword}%", f"%{search_keyword}%"]
        
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def get_member_by_id(member_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM members WHERE id = %s", (member_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

def create_member(member_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Check if email exists
        cursor.execute("SELECT id FROM members WHERE email = %s", (member_data.email,))
        if cursor.fetchone():
            return None # Indicate duplicate

        # joined_date is required by DB, using current date
        from datetime import datetime
        current_date = datetime.now().date()
        
        cursor.execute(
            "INSERT INTO members (name, email, phone, joined_date) VALUES (%s, %s, %s, %s)",
            (member_data.name, member_data.email, member_data.phone, current_date)
        )
        conn.commit()
        return cursor.lastrowid
    finally:
        cursor.close()
        conn.close()

def update_member(member_id, member_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        fields = []
        values = []
        if member_data.name:
            fields.append("name = %s")
            values.append(member_data.name)
        if member_data.email:
            fields.append("email = %s")
            values.append(member_data.email)
        if member_data.phone:
            fields.append("phone = %s")
            values.append(member_data.phone)
        if member_data.status:
            fields.append("status = %s")
            values.append(member_data.status)
        
        if not fields:
            return False

        values.append(member_id)
        query = f"UPDATE members SET {', '.join(fields)} WHERE id = %s"
        cursor.execute(query, values)
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()

def delete_member(member_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Delete associated transactions first
        cursor.execute("DELETE FROM transactions WHERE member_id = %s", (member_id,))
        # Then delete the member
        cursor.execute("DELETE FROM members WHERE id = %s", (member_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()

def deactivate_member(member_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE members SET status = 'inactive' WHERE id = %s", (member_id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()
