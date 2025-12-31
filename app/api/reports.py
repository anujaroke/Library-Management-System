from fastapi import APIRouter, Depends
from app.core.database import get_db_connection
from app.api.auth import get_current_user

router = APIRouter()

@router.get("/most-borrowed")
def get_most_borrowed_books(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT b.title, COUNT(t.book_id) as borrow_count 
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            GROUP BY t.book_id
            ORDER BY borrow_count DESC
            LIMIT 5
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

@router.get("/overdue")
def get_overdue_books(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        # Assuming overdue if status is 'issued' and issue_date is older than 14 days
        # This logic should match the fine calculation logic ideally
        query = """
            SELECT b.title, m.name as member_name, t.issue_date
            FROM transactions t
            JOIN books b ON t.book_id = b.id
            JOIN members m ON t.member_id = m.id
            WHERE t.status = 'issued' AND t.issue_date < DATE_SUB(NOW(), INTERVAL 14 DAY)
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()

@router.get("/member-status")
def get_member_status_report(current_user: dict = Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        query = """
            SELECT status, COUNT(*) as count
            FROM members
            GROUP BY status
        """
        cursor.execute(query)
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
