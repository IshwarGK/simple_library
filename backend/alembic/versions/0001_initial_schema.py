"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-10
"""
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "books",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("title", sa.String(255), nullable=False),
        sa.Column("author", sa.String(255), nullable=False),
        sa.Column("isbn", sa.String(20), unique=True, nullable=True),
        sa.Column("genre", sa.String(100), nullable=True),
        sa.Column("published_year", sa.SmallInteger(), nullable=True),
        sa.Column("total_copies", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("available_copies", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.CheckConstraint("total_copies >= 1", name="ck_books_total_copies"),
        sa.CheckConstraint("available_copies >= 0", name="ck_books_available_copies"),
        sa.CheckConstraint("available_copies <= total_copies", name="ck_books_copies_consistency"),
    )
    op.create_index("ix_books_id", "books", ["id"])
    op.create_index("ix_books_isbn", "books", ["isbn"])

    op.create_table(
        "members",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("email", sa.String(255), nullable=False, unique=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("address", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default="true"),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_members_id", "members", ["id"])
    op.create_index("ix_members_email", "members", ["email"])

    op.create_table(
        "borrowing_records",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("book_id", sa.Integer(), sa.ForeignKey("books.id"), nullable=False),
        sa.Column("member_id", sa.Integer(), sa.ForeignKey("members.id"), nullable=False),
        sa.Column("borrowed_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("due_date", sa.Date(), nullable=False),
        sa.Column("returned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("status", sa.Enum("active", "returned", "overdue", name="borrowstatus"), nullable=False, server_default="active"),
        sa.Column("fine_amount", sa.Numeric(6, 2), nullable=False, server_default="0.00"),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
    )
    op.create_index("ix_borrowing_records_id", "borrowing_records", ["id"])

    # Partial unique index: a member can only have one active borrow of any given book
    op.execute(
        """
        CREATE UNIQUE INDEX uq_active_borrow
        ON borrowing_records (book_id, member_id)
        WHERE status IN ('active', 'overdue')
        """
    )


def downgrade() -> None:
    op.drop_index("uq_active_borrow", table_name="borrowing_records")
    op.drop_table("borrowing_records")
    sa.Enum(name="borrowstatus").drop(op.get_bind())
    op.drop_table("members")
    op.drop_table("books")
