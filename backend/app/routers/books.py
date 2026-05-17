from typing import Optional

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.book import BookCreate, BookListResponse, BookResponse, BookUpdate
from app.services import book_service


def list_books(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, max_length=100),
    db: Session = Depends(get_db),
) -> BookListResponse:
    books, total = book_service.list_books(db, skip=skip, limit=limit, search=search)
    return {"items": books, "total": total, "skip": skip, "limit": limit}


def create_book(data: BookCreate, db: Session = Depends(get_db)) -> BookResponse:
    return book_service.create_book(db, data)


def get_book(book_id: int, db: Session = Depends(get_db)) -> BookResponse:
    return book_service.get_book(db, book_id)


def update_book(book_id: int, data: BookUpdate, db: Session = Depends(get_db)) -> BookResponse:
    return book_service.update_book(db, book_id, data)


def delete_book(book_id: int, db: Session = Depends(get_db)) -> None:
    book_service.delete_book(db, book_id)
