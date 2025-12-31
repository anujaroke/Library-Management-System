from fastapi import APIRouter, HTTPException, Depends, status
from typing import List
from app.schemas.transactions import Transaction, TransactionIssue, TransactionReturn
from app.models.transactions_model import get_active_transactions, issue_book, return_book, check_member_eligibility
from app.api.auth import get_current_user

router = APIRouter()

@router.get("/active", response_model=List[Transaction])
def read_active_transactions(current_user: dict = Depends(get_current_user)):
    return get_active_transactions()

@router.post("/issue", status_code=status.HTTP_201_CREATED)
def issue_book_to_member(transaction: TransactionIssue, current_user: dict = Depends(get_current_user)):
    try:
        eligible, message = check_member_eligibility(transaction.member_id)
        if not eligible:
            raise HTTPException(status_code=400, detail=message)
        
        success, message = issue_book(transaction)
        if not success:
            raise HTTPException(status_code=400, detail=message)
        
        return {"message": message}
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        with open("db_debug.log", "a") as f:
            f.write(f"Endpoint Error in issue_book_to_member: {e}\n")
            traceback.print_exc(file=f)
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/return")
def return_borrowed_book(transaction: TransactionReturn, current_user: dict = Depends(get_current_user)):
    success, message = return_book(transaction.book_id, transaction.member_id)
    if not success:
        raise HTTPException(status_code=400, detail=message)
    
    return {"message": message}
