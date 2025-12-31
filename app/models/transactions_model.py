import mysql.connector
from datetime import datetime, date
from app.core.database import get_db_connection

def get_active_transactions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM transactions WHERE return_date IS NULL")
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

def check_member_eligibility(member_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Check active transactions count (return_date is NULL)
        cursor.execute("SELECT COUNT(*) as count FROM transactions WHERE member_id = %s AND return_date IS NULL", (member_id,))
        count = cursor.fetchone()['count']
        if count >= 3:
            return False, "Member has reached maximum limit of 3 books"

        # Check outstanding fines
        # Note: 'fine_amount' is presumably 'fine' in schema (fine DECIMAL(10, 2)). Schema said 'fine'.
        # Let's check schema again or fix to 'fine'. 
        # Schema line 42: fine DECIMAL(10, 2) DEFAULT 0.00
        # So it should be 'fine', not 'fine_amount'
        cursor.execute("SELECT SUM(fine) as total_fine FROM transactions WHERE member_id = %s AND return_date IS NOT NULL", (member_id,))
        result = cursor.fetchone()
        total_fine = result['total_fine'] if result['total_fine'] else 0
        if total_fine > 10: 
            return False, "Member has outstanding fines exceeding limit"
        
        return True, ""
    finally:
        cursor.close()
        conn.close()

def issue_book(transaction_data):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        # Check book availability
        cursor.execute("SELECT available_copies FROM books WHERE id = %s", (transaction_data.book_id,))
        book = cursor.fetchone()
        if not book:
            return False, "Book not found"
        if book[0] < 1:
            return False, "Book not available"

        # Calculate dates
        issue_date = datetime.now().date()
        # due_date is not in schema? Schema: issue_date, return_date, status, fine.
        # Schema line 35-45: transactions(id, book_id, member_id, issue_date, return_date, status, fine)
        # No due_date column in schema. 
        # We should check if we need to add it or ignore it.
        # If schema doesn't have it, insert will fail. 
        # Let's remove due_date from insert or alter schema. 
        # Given instruction "fix errors", I should stick to schema or fix schema. 
        # Let's assume schema is source of truth and remove due_date from insert.
        
        cursor.execute(
            "INSERT INTO transactions (book_id, member_id, issue_date, status) VALUES (%s, %s, %s, 'issued')",
            (transaction_data.book_id, transaction_data.member_id, issue_date)
        )
        
        # Decrease available copies
        cursor.execute("UPDATE books SET available_copies = available_copies - 1 WHERE id = %s", (transaction_data.book_id,))
        
        conn.commit()
        return True, "Book issued successfully"
    except Exception as e:
        conn.rollback()
        with open("db_debug.log", "a") as f:
            f.write(f"Error in issue_book: {e}\n")
            import traceback
            traceback.print_exc(file=f)
        return False, str(e)
    finally:
        cursor.close()
        conn.close()

def return_book(book_id, member_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True, buffered=True)
    try:
        # Get active transaction details
        cursor.execute(
            "SELECT * FROM transactions WHERE book_id = %s AND member_id = %s AND return_date IS NULL", 
            (book_id, member_id)
        )
        transaction = cursor.fetchone()
        if not transaction:
            return False, "Active transaction not found for this book and member"

        transaction_id = transaction['id']

        # Calculate fine
        issue_date = transaction['issue_date']
        # Ensure issue_date is a datetime/date object
        if isinstance(issue_date, datetime):
            issue_date = issue_date.date()
            
        return_date = datetime.now().date()
        
        # We don't have due_date in DB. Let's assume 14 days policy here in code if we can't persist it.
        from datetime import timedelta
        due_date = issue_date + timedelta(days=14)
        
        fine = 0.0
        if return_date > due_date:
            overdue_days = (return_date - due_date).days
            fine = overdue_days * 5.0 # Assuming 5 units fine per day

        # Update transaction
        cursor.execute(
            "UPDATE transactions SET return_date = %s, fine = %s, status = 'returned' WHERE id = %s",
            (return_date, fine, transaction_id)
        )

        # Increase available copies
        cursor.execute("UPDATE books SET available_copies = available_copies + 1 WHERE id = %s", (book_id,))

        conn.commit()
        return True, f"Book returned successfully. Fine: {fine}"
    except Exception as e:
        conn.rollback()
        return False, str(e)
    finally:
        cursor.close()
        conn.close()
