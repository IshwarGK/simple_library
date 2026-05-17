import logging
from typing import Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.models.borrowing import BorrowStatus
from app.models.member import Member
from app.schemas.member import MemberCreate, MemberUpdate

logger = logging.getLogger(__name__)


def get_member(db: Session, member_id: int) -> Member:
    member = db.query(Member).filter(Member.id == member_id, Member.is_deleted == False).first()
    if not member:
        raise NotFoundError(f"Member {member_id} not found")
    return member


def list_members(
    db: Session,
    skip: int = 0,
    limit: int = 20,
    search: Optional[str] = None,
) -> tuple[list[Member], int]:
    query = db.query(Member).filter(Member.is_deleted == False)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (Member.name.ilike(pattern)) | (Member.email.ilike(pattern))
        )
    total = query.with_entities(func.count(Member.id)).scalar()
    members = query.offset(skip).limit(limit).all()
    return members, total


def create_member(db: Session, data: MemberCreate) -> Member:
    existing = db.query(Member).filter(Member.email == data.email, Member.is_deleted == False).first()
    if existing:
        raise ConflictError("A member with this email already exists")

    member = Member(**data.model_dump())
    db.add(member)
    db.commit()
    db.refresh(member)
    logger.info("Created member id=%s email=%r", member.id, member.email)
    return member


def update_member(db: Session, member_id: int, data: MemberUpdate) -> Member:
    member = get_member(db, member_id)

    if data.email and data.email != member.email:
        existing = db.query(Member).filter(Member.email == data.email, Member.is_deleted == False).first()
        if existing:
            raise ConflictError("A member with this email already exists")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(member, field, value)

    db.commit()
    db.refresh(member)
    logger.info("Updated member id=%s", member_id)
    return member


def delete_member(db: Session, member_id: int) -> None:
    member = get_member(db, member_id)

    active_borrows = any(b.status in (BorrowStatus.active, BorrowStatus.overdue) for b in member.borrowings)
    if active_borrows:
        raise BusinessRuleError("Cannot delete member — they have active borrowings")

    member.is_deleted = True
    db.commit()
    logger.info("Soft-deleted member id=%s", member_id)
