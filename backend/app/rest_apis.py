from fastapi import APIRouter

from app.routers import books, borrowings, members
from app.schemas.book import BookListResponse, BookResponse
from app.schemas.borrowing import BorrowListResponse, BorrowResponse
from app.schemas.member import MemberListResponse, MemberResponse

api_router = APIRouter()

# ── Books ──────────────────────────────────────────────────────────────────────

api_router.add_api_route(
    path="/api/books",
    endpoint=books.list_books,
    methods=["GET"],
    response_model=BookListResponse,
    name="list_books",
)
api_router.add_api_route(
    path="/api/books",
    endpoint=books.create_book,
    methods=["POST"],
    response_model=BookResponse,
    status_code=201,
    name="create_book",
)
api_router.add_api_route(
    path="/api/books/{book_id}",
    endpoint=books.get_book,
    methods=["GET"],
    response_model=BookResponse,
    name="get_book",
)
api_router.add_api_route(
    path="/api/books/{book_id}",
    endpoint=books.update_book,
    methods=["PUT"],
    response_model=BookResponse,
    name="update_book",
)
api_router.add_api_route(
    path="/api/books/{book_id}",
    endpoint=books.delete_book,
    methods=["DELETE"],
    status_code=204,
    name="delete_book",
)

# ── Members ────────────────────────────────────────────────────────────────────

api_router.add_api_route(
    path="/api/members",
    endpoint=members.list_members,
    methods=["GET"],
    response_model=MemberListResponse,
    name="list_members",
)
api_router.add_api_route(
    path="/api/members",
    endpoint=members.create_member,
    methods=["POST"],
    response_model=MemberResponse,
    status_code=201,
    name="create_member",
)
api_router.add_api_route(
    path="/api/members/{member_id}",
    endpoint=members.get_member,
    methods=["GET"],
    response_model=MemberResponse,
    name="get_member",
)
api_router.add_api_route(
    path="/api/members/{member_id}",
    endpoint=members.update_member,
    methods=["PUT"],
    response_model=MemberResponse,
    name="update_member",
)
api_router.add_api_route(
    path="/api/members/{member_id}",
    endpoint=members.delete_member,
    methods=["DELETE"],
    status_code=204,
    name="delete_member",
)
api_router.add_api_route(
    path="/api/members/{member_id}/borrowings",
    endpoint=members.get_member_borrowings,
    methods=["GET"],
    response_model=BorrowListResponse,
    name="get_member_borrowings",
)

# ── Borrowings ─────────────────────────────────────────────────────────────────

api_router.add_api_route(
    path="/api/borrowings/overdue",
    endpoint=borrowings.list_overdue,
    methods=["GET"],
    response_model=BorrowListResponse,
    name="list_overdue",
)
api_router.add_api_route(
    path="/api/borrowings",
    endpoint=borrowings.list_borrowings,
    methods=["GET"],
    response_model=BorrowListResponse,
    name="list_borrowings",
)
api_router.add_api_route(
    path="/api/borrowings",
    endpoint=borrowings.borrow_book,
    methods=["POST"],
    response_model=BorrowResponse,
    status_code=201,
    name="borrow_book",
)
api_router.add_api_route(
    path="/api/borrowings/{borrowing_id}",
    endpoint=borrowings.get_borrowing,
    methods=["GET"],
    response_model=BorrowResponse,
    name="get_borrowing",
)
api_router.add_api_route(
    path="/api/borrowings/{borrowing_id}/return",
    endpoint=borrowings.return_book,
    methods=["PUT"],
    response_model=BorrowResponse,
    name="return_book",
)
api_router.add_api_route(
    path="/api/borrowings/sync-overdue",
    endpoint=borrowings.sync_overdue,
    methods=["POST"],
    name="sync_overdue",
)
