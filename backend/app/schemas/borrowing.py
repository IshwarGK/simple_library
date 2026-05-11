from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from pydantic import BaseModel, Field

from app.models.borrowing import BorrowStatus
from app.schemas.book import BookResponse
from app.schemas.member import MemberResponse


class BorrowCreate(BaseModel):
    book_id: int = Field(..., gt=0)
    member_id: int = Field(..., gt=0)


class BorrowResponse(BaseModel):
    id: int
    book_id: int
    member_id: int
    borrowed_at: datetime
    due_date: date
    returned_at: Optional[datetime]
    status: BorrowStatus
    fine_amount: Decimal
    book: BookResponse
    member: MemberResponse
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BorrowListResponse(BaseModel):
    items: list[BorrowResponse]
    total: int
    skip: int
    limit: int
