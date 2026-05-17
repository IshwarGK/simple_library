import logging
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.config import settings
from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.models.book import Book
from app.models.borrowing import BorrowStatus, BorrowingRecord
from app.models.member import Member
from app.schemas.borrowing import BorrowCreate

logger = logging.getLogger(__name__)


def get_borrowing(db: Session, borrowing_id: int) -> BorrowingRecord:
    record = db.query(BorrowingRecord).filter(BorrowingRecord.id == borrowing_id).first()
    if not record:
        raise NotFoundError(f"Borrowing record {borrowing_id} not found")
    return record


def list_borrowings(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    status: Optional[BorrowStatus] = None,
    member_id: Optional[int] = None,
    book_id: Optional[int] = None,
) -> tuple[list[BorrowingRecord], int]:
    query = db.query(BorrowingRecord)
    if status:
        query = query.filter(BorrowingRecord.status == status)
    if member_id:
        query = query.filter(BorrowingRecord.member_id == member_id)
    if book_id:
        query = query.filter(BorrowingRecord.book_id == book_id)
    total = query.with_entities(func.count(BorrowingRecord.id)).scalar()
    records = query.order_by(BorrowingRecord.borrowed_at.desc()).offset(skip).limit(limit).all()
    return records, total


def borrow_book(db: Session, data: BorrowCreate) -> BorrowingRecord:
    # Row-level lock to prevent concurrent borrow race condition
    book = db.query(Book).filter(Book.id == data.book_id, Book.is_deleted == False).with_for_update().first()
    if not book:
        raise NotFoundError(f"Book {data.book_id} not found")

    if book.available_copies <= 0:
        raise ConflictError("No copies of this book are currently available")

    member = db.query(Member).filter(Member.id == data.member_id, Member.is_deleted == False).first()
    if not member:
        raise NotFoundError(f"Member {data.member_id} not found")

    if not member.is_active:
        raise BusinessRuleError("Member account is inactive")

    # Prevent member from borrowing the same book twice simultaneously
    active_borrow = (
        db.query(BorrowingRecord)
        .filter(
            BorrowingRecord.book_id == data.book_id,
            BorrowingRecord.member_id == data.member_id,
            BorrowingRecord.status.in_([BorrowStatus.active, BorrowStatus.overdue]),
        )
        .first()
    )
    if active_borrow:
        raise ConflictError("This member already has an active borrow for this book")

    due_date = date.today() + timedelta(days=settings.loan_period_days)
    record = BorrowingRecord(
        book_id=data.book_id,
        member_id=data.member_id,
        due_date=due_date,
        status=BorrowStatus.active,
        fine_amount=Decimal("0.00"),
    )
    book.available_copies -= 1
    db.add(record)
    db.commit()
    db.refresh(record)
    logger.info("Borrow created id=%s book=%s member=%s due=%s", record.id, data.book_id, data.member_id, due_date)
    return record


def return_book(db: Session, borrowing_id: int) -> BorrowingRecord:
    record = get_borrowing(db, borrowing_id)

    if record.status == BorrowStatus.returned:
        raise ConflictError("This book has already been returned")

    today = date.today()
    fine = Decimal("0.00")
    if today > record.due_date:
        overdue_days = (today - record.due_date).days
        fine = Decimal(str(overdue_days)) * Decimal(str(settings.fine_rate_per_day))

    record.returned_at = datetime.utcnow()
    record.status = BorrowStatus.returned
    record.fine_amount = fine

    # Row-level lock to safely increment available_copies
    book = db.query(Book).filter(Book.id == record.book_id).with_for_update().first()
    book.available_copies += 1

    db.commit()
    db.refresh(record)
    logger.info("Book returned borrowing_id=%s fine=%s", borrowing_id, fine)
    return record


def list_overdue(db: Session, skip: int = 0, limit: int = 20) -> tuple[list[BorrowingRecord], int]:
    today = date.today()
    # Query records that are either already marked overdue or are active and past their due date,
    # without mutating state — use sync_overdue() for the status update.
    from sqlalchemy import or_, and_
    query = db.query(BorrowingRecord).filter(
        or_(
            BorrowingRecord.status == BorrowStatus.overdue,
            and_(
                BorrowingRecord.status == BorrowStatus.active,
                BorrowingRecord.due_date < today,
            ),
        )
    )
    total = query.with_entities(func.count(BorrowingRecord.id)).scalar()
    records = query.order_by(BorrowingRecord.due_date.asc()).offset(skip).limit(limit).all()
    return records, total


def sync_overdue(db: Session) -> int:
    """Mark all active records past their due date as overdue. Returns the count updated."""
    today = date.today()
    updated = db.query(BorrowingRecord).filter(
        BorrowingRecord.status == BorrowStatus.active,
        BorrowingRecord.due_date < today,
    ).update({"status": BorrowStatus.overdue}, synchronize_session=False)
    db.commit()
    return updated
