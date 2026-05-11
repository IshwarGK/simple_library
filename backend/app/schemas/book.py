from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, field_validator


class BookBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author: str = Field(..., min_length=1, max_length=255)
    isbn: Optional[str] = Field(None, max_length=20)
    genre: Optional[str] = Field(None, max_length=100)
    published_year: Optional[int] = None
    total_copies: int = Field(1, ge=1)

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.replace("-", "").replace(" ", "").isalnum():
            raise ValueError("ISBN must contain only alphanumeric characters, hyphens, or spaces")
        return v

    @field_validator("published_year")
    @classmethod
    def validate_published_year(cls, v: Optional[int]) -> Optional[int]:
        if v is not None:
            current_year = datetime.now().year
            if v > current_year:
                raise ValueError(f"published_year cannot be in the future (max: {current_year})")
            if v < 1000:
                raise ValueError("published_year must be at least 1000")
        return v


class BookCreate(BookBase):
    pass


class BookUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    author: Optional[str] = Field(None, min_length=1, max_length=255)
    isbn: Optional[str] = Field(None, max_length=20)
    genre: Optional[str] = Field(None, max_length=100)
    published_year: Optional[int] = None
    total_copies: Optional[int] = Field(None, ge=1)

    @field_validator("isbn")
    @classmethod
    def validate_isbn(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.replace("-", "").replace(" ", "").isalnum():
            raise ValueError("ISBN must contain only alphanumeric characters, hyphens, or spaces")
        return v

    @field_validator("published_year")
    @classmethod
    def validate_published_year(cls, v: Optional[int]) -> Optional[int]:
        if v is not None:
            current_year = datetime.now().year
            if v > current_year:
                raise ValueError(f"published_year cannot be in the future (max: {current_year})")
            if v < 1000:
                raise ValueError("published_year must be at least 1000")
        return v


class BookResponse(BaseModel):
    id: int
    title: str
    author: str
    isbn: Optional[str]
    genre: Optional[str]
    published_year: Optional[int]
    total_copies: int
    available_copies: int
    is_deleted: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class BookListResponse(BaseModel):
    items: list[BookResponse]
    total: int
    skip: int
    limit: int
