from typing import Optional

from fastapi import Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.borrowing import BorrowStatus
from app.schemas.borrowing import BorrowCreate, BorrowListResponse, BorrowResponse
from app.services import borrowing_service


def list_overdue(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> BorrowListResponse:
    records, total = borrowing_service.list_overdue(db, skip=skip, limit=limit)
    return {"items": records, "total": total, "skip": skip, "limit": limit}


def list_borrowings(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[BorrowStatus] = Query(None),
    member_id: Optional[int] = Query(None, gt=0),
    book_id: Optional[int] = Query(None, gt=0),
    db: Session = Depends(get_db),
) -> BorrowListResponse:
    records, total = borrowing_service.list_borrowings(
        db, skip=skip, limit=limit, status=status, member_id=member_id, book_id=book_id
    )
    return {"items": records, "total": total, "skip": skip, "limit": limit}


def borrow_book(data: BorrowCreate, db: Session = Depends(get_db)) -> BorrowResponse:
    return borrowing_service.borrow_book(db, data)


def get_borrowing(borrowing_id: int, db: Session = Depends(get_db)) -> BorrowResponse:
    return borrowing_service.get_borrowing(db, borrowing_id)


def return_book(borrowing_id: int, db: Session = Depends(get_db)) -> BorrowResponse:
    return borrowing_service.return_book(db, borrowing_id)


def sync_overdue(db: Session = Depends(get_db)) -> dict:
    count = borrowing_service.sync_overdue(db)
    return {"updated": count}
