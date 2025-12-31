from pydantic import BaseModel
from typing import Optional

class BookBase(BaseModel):
    title: str
    author: str

class BookCreate(BookBase):
    category_id: int
    total_copies: int

class BookUpdate(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    total_copies: Optional[int] = None

class Book(BookBase):
    id: int
    total_copies: int
    available_copies: int
    category_name: Optional[str] = None

    class Config:
        from_attributes = True
