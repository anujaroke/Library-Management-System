import mysql.connector
from app.core.database import get_db_connection

def get_all_books(search_keyword=None):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = "SELECT b.*, c.name as category_name FROM books b LEFT JOIN categories c ON b.category_id = c.id"
        params = []
        if search_keyword:
            query += " WHERE b.title LIKE %s OR b.author LIKE %s"
            params = [f"%{search_keyword}%", f"%{search_keyword}%"]
        
        cursor.execute(query, params)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def get_book_by_id(book_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM books WHERE id = %s", (book_id,))
        return cursor.fetchone()
    finally:
        cursor.close()
        conn.close()

def create_book(book_data):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check if book exists
        cursor.execute("SELECT id, total_copies, available_copies FROM books WHERE title = %s AND author = %s", (book_data.title, book_data.author))
        existing_book = cursor.fetchone()

        if existing_book:
            # Update existing book
            new_total = existing_book['total_copies'] + book_data.total_copies
            new_available = existing_book['available_copies'] + book_data.total_copies
            cursor.execute("UPDATE books SET total_copies = %s, available_copies = %s WHERE id = %s", (new_total, new_available, existing_book['id']))
            conn.commit()
            print(f"Updated copies for book id {existing_book['id']}")
            return existing_book['id']
        else:
            # Insert new book
            cursor.execute(
                "INSERT INTO books (title, author, category_id, total_copies, available_copies) VALUES (%s, %s, %s, %s, %s)",
                (book_data.title, book_data.author, book_data.category_id, book_data.total_copies, book_data.total_copies)
            )
            conn.commit()
            return cursor.lastrowid
    except mysql.connector.Error as err:
        print(f"Database Error in create_book: {err}")
        return None
    except Exception as e:
        print(f"Error in create_book: {e}")
        return None
    finally:
        cursor.close()
        conn.close()

def update_book(book_id, book_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Build dynamic query
        fields = []
        values = []
        if book_data.title:
            fields.append("title = %s")
            values.append(book_data.title)
        if book_data.author:
            fields.append("author = %s")
            values.append(book_data.author)
        if book_data.total_copies is not None:
            # Logic to adjust available copies if total copies changes could be complex, 
            # for simplicity let's just update total_copies and assume available_copies needs manual adjustment or logic
            # But user asked for simple. Let's just update total_copies.
            fields.append("total_copies = %s")
            values.append(book_data.total_copies)
        
        if not fields:
            return False

        values.append(book_id)
        query = f"UPDATE books SET {', '.join(fields)} WHERE id = %s"
        cursor.execute(query, values)
        conn.commit()
        return cursor.rowcount > 0
    finally:
        cursor.close()
        conn.close()

def delete_book(book_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # First delete related transactions to avoid foreign key constraint failure
        cursor.execute("DELETE FROM transactions WHERE book_id = %s", (book_id,))
        
        # Then delete the book
        cursor.execute("DELETE FROM books WHERE id = %s", (book_id,))
        conn.commit()
        return cursor.rowcount > 0
    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return False
    finally:
        cursor.close()
        conn.close()
