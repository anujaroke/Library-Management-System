from pydantic import BaseModel
from typing import Optional
from datetime import datetime, date

class TransactionBase(BaseModel):
    book_id: int
    member_id: int

class TransactionIssue(TransactionBase):
    pass

class TransactionReturn(BaseModel):
    book_id: int
    member_id: int

class Transaction(TransactionBase):
    id: int
    issue_date: datetime
    return_date: Optional[datetime]
    status: str
    fine: Optional[float]

    class Config:
        from_attributes = True
