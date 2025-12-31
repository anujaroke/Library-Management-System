from fastapi import APIRouter
from typing import List
from app.schemas.categories import Category
from app.models.categories_model import get_all_categories

router = APIRouter()

@router.get("/", response_model=List[Category])
def read_categories():
    return get_all_categories()
