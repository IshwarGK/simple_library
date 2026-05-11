from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.borrowing import BorrowListResponse
from app.schemas.member import MemberCreate, MemberListResponse, MemberResponse, MemberUpdate
from app.services import borrowing_service, member_service

router = APIRouter(prefix="/api/members", tags=["members"])


@router.get("", response_model=MemberListResponse)
def list_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, max_length=100),
    db: Session = Depends(get_db),
):
    members, total = member_service.list_members(db, skip=skip, limit=limit, search=search)
    return {"items": members, "total": total, "skip": skip, "limit": limit}


@router.post("", response_model=MemberResponse, status_code=201)
def create_member(data: MemberCreate, db: Session = Depends(get_db)):
    return member_service.create_member(db, data)


@router.get("/{member_id}", response_model=MemberResponse)
def get_member(member_id: int, db: Session = Depends(get_db)):
    return member_service.get_member(db, member_id)


@router.put("/{member_id}", response_model=MemberResponse)
def update_member(member_id: int, data: MemberUpdate, db: Session = Depends(get_db)):
    return member_service.update_member(db, member_id, data)


@router.delete("/{member_id}", status_code=204)
def delete_member(member_id: int, db: Session = Depends(get_db)):
    member_service.delete_member(db, member_id)


@router.get("/{member_id}/borrowings", response_model=BorrowListResponse)
def get_member_borrowings(
    member_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    member_service.get_member(db, member_id)  # ensures member exists
    records, total = borrowing_service.list_borrowings(db, skip=skip, limit=limit, member_id=member_id)
    return {"items": records, "total": total, "skip": skip, "limit": limit}
