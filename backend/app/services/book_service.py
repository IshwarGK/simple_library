import logging
from typing import Optional

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.models.borrowing import BorrowStatus
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate

logger = logging.getLogger(__name__)


def get_book(db: Session, book_id: int) -> Book:
    book = db.query(Book).filter(Book.id == book_id, Book.is_deleted == False).first()
    if not book:
        raise NotFoundError(f"Book {book_id} not found")
    return book


def list_books(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
) -> tuple[list[Book], int]:
    query = db.query(Book).filter(Book.is_deleted == False)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Book.title.ilike(pattern),
                Book.author.ilike(pattern),
                Book.isbn.ilike(pattern),
            )
        )
    total = query.with_entities(func.count(Book.id)).scalar()
    books = query.offset(skip).limit(limit).all()
    return books, total


def create_book(db: Session, data: BookCreate) -> Book:
    if data.isbn:
        existing = db.query(Book).filter(Book.isbn == data.isbn, Book.is_deleted == False).first()
        if existing:
            raise ConflictError("A book with this ISBN already exists")

    book = Book(
        title=data.title,
        author=data.author,
        isbn=data.isbn,
        genre=data.genre,
        published_year=data.published_year,
        total_copies=data.total_copies,
        available_copies=data.total_copies,
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    logger.info("Created book id=%s title=%r", book.id, book.title)
    return book


def update_book(db: Session, book_id: int, data: BookUpdate) -> Book:
    book = get_book(db, book_id)

    if data.isbn and data.isbn != book.isbn:
        existing = db.query(Book).filter(Book.isbn == data.isbn, Book.is_deleted == False).first()
        if existing:
            raise ConflictError("A book with this ISBN already exists")

    if data.total_copies is not None:
        currently_borrowed = book.total_copies - book.available_copies
        if data.total_copies < currently_borrowed:
            raise BusinessRuleError(
                f"Cannot set total_copies below {currently_borrowed} — that many copies are currently borrowed"
            )
        diff = data.total_copies - book.total_copies
        book.available_copies = book.available_copies + diff
        book.total_copies = data.total_copies

    update_data = data.model_dump(exclude_unset=True, exclude={"total_copies"})
    for field, value in update_data.items():
        setattr(book, field, value)

    db.commit()
    db.refresh(book)
    logger.info("Updated book id=%s", book_id)
    return book


def delete_book(db: Session, book_id: int) -> None:
    book = get_book(db, book_id)

    active_borrows = any(b.status in (BorrowStatus.active, BorrowStatus.overdue) for b in book.borrowings)
    if active_borrows:
        raise BusinessRuleError("Cannot delete book — it has active borrowings")

    book.is_deleted = True
    db.commit()
    logger.info("Soft-deleted book id=%s", book_id)
