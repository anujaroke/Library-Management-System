from fastapi import APIRouter, HTTPException, Depends, status
from typing import List, Optional
from app.schemas.books import Book, BookCreate, BookUpdate
from app.models.books_model import get_all_books, get_book_by_id, create_book, update_book, delete_book
from app.api.auth import get_current_user

router = APIRouter()

@router.get("/", response_model=List[Book])
def read_books(keyword: Optional[str] = None):
    return get_all_books(keyword)

@router.get("/{book_id}", response_model=Book)
def read_book(book_id: int):
    book = get_book_by_id(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("/", response_model=dict, status_code=status.HTTP_201_CREATED)
def add_book(book: BookCreate, current_user: dict = Depends(get_current_user)):
    try:
        book_id = create_book(book)
        if book_id:
            return {"id": book_id, "message": "Book added successfully"}
        else:
             raise HTTPException(status_code=500, detail="Failed to create book")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{book_id}")
def update_book_details(book_id: int, book: BookUpdate, current_user: dict = Depends(get_current_user)):
    if update_book(book_id, book):
        return {"message": "Book updated successfully"}
    raise HTTPException(status_code=404, detail="Book not found")

@router.delete("/{book_id}")
def remove_book(book_id: int, current_user: dict = Depends(get_current_user)):
    if delete_book(book_id):
        return {"message": "Book deleted successfully"}
    raise HTTPException(status_code=404, detail="Book not found")
