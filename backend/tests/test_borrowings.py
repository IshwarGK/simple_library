"""Unit tests for borrowing endpoints and borrowing_service business logic."""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.borrowing import BorrowStatus, BorrowingRecord
from tests.conftest import borrow, make_book, make_member


class TestBorrowBook:
    def test_borrow_success(self, client: TestClient):
        book = make_book(client, total_copies=2)
        member = make_member(client)
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": member["id"]})
        assert r.status_code == 201
        data = r.json()
        assert data["status"] == "active"
        assert data["book_id"] == book["id"]
        assert data["member_id"] == member["id"]

    def test_borrow_decrements_available_copies(self, client: TestClient):
        book = make_book(client, total_copies=3)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.get(f"/api/books/{book['id']}")
        assert r.json()["available_copies"] == 2

    def test_due_date_is_set(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        assert rec["due_date"] is not None
        due = date.fromisoformat(rec["due_date"])
        expected = date.today() + timedelta(days=14)
        assert due == expected

    def test_borrow_last_copy_makes_book_unavailable(self, client: TestClient):
        book = make_book(client, total_copies=1)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.get(f"/api/books/{book['id']}")
        assert r.json()["available_copies"] == 0

    def test_borrow_unavailable_book_returns_409(self, client: TestClient):
        book = make_book(client, total_copies=1)
        member1 = make_member(client, email="m1@example.com")
        member2 = make_member(client, email="m2@example.com")
        borrow(client, book["id"], member1["id"])
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": member2["id"]})
        assert r.status_code == 409

    def test_borrow_same_book_twice_returns_409(self, client: TestClient):
        book = make_book(client, total_copies=2)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": member["id"]})
        assert r.status_code == 409

    def test_borrow_inactive_member_returns_400(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        client.put(f"/api/members/{member['id']}", json={"is_active": False})
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": member["id"]})
        assert r.status_code == 400

    def test_borrow_nonexistent_book_returns_404(self, client: TestClient):
        member = make_member(client)
        r = client.post("/api/borrowings", json={"book_id": 9999, "member_id": member["id"]})
        assert r.status_code == 404

    def test_borrow_nonexistent_member_returns_404(self, client: TestClient):
        book = make_book(client)
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": 9999})
        assert r.status_code == 404

    def test_multiple_members_can_borrow_different_copies(self, client: TestClient):
        book = make_book(client, total_copies=3)
        m1 = make_member(client, email="m1@example.com")
        m2 = make_member(client, email="m2@example.com")
        m3 = make_member(client, email="m3@example.com")
        borrow(client, book["id"], m1["id"])
        borrow(client, book["id"], m2["id"])
        borrow(client, book["id"], m3["id"])
        assert client.get(f"/api/books/{book['id']}").json()["available_copies"] == 0


class TestReturnBook:
    def test_return_success(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        r = client.put(f"/api/borrowings/{rec['id']}/return")
        assert r.status_code == 200
        data = r.json()
        assert data["status"] == "returned"
        assert data["returned_at"] is not None

    def test_return_increments_available_copies(self, client: TestClient):
        book = make_book(client, total_copies=1)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        client.put(f"/api/borrowings/{rec['id']}/return")
        assert client.get(f"/api/books/{book['id']}").json()["available_copies"] == 1

    def test_return_already_returned_returns_409(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        client.put(f"/api/borrowings/{rec['id']}/return")
        r = client.put(f"/api/borrowings/{rec['id']}/return")
        assert r.status_code == 409

    def test_return_nonexistent_returns_404(self, client: TestClient):
        r = client.put("/api/borrowings/9999/return")
        assert r.status_code == 404

    def test_no_fine_when_returned_on_time(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        r = client.put(f"/api/borrowings/{rec['id']}/return")
        assert float(r.json()["fine_amount"]) == 0.0

    def test_fine_charged_when_overdue(self, client: TestClient, db: Session):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])

        # Manually backdate the due_date in the DB to simulate overdue
        record = db.query(BorrowingRecord).filter(BorrowingRecord.id == rec["id"]).first()
        record.due_date = date.today() - timedelta(days=3)
        db.commit()

        r = client.put(f"/api/borrowings/{rec['id']}/return")
        assert r.status_code == 200
        fine = float(r.json()["fine_amount"])
        assert fine == pytest.approx(3 * 0.50)

    def test_after_return_member_can_borrow_same_book_again(self, client: TestClient):
        book = make_book(client, total_copies=1)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        client.put(f"/api/borrowings/{rec['id']}/return")
        r = client.post("/api/borrowings", json={"book_id": book["id"], "member_id": member["id"]})
        assert r.status_code == 201


class TestListBorrowings:
    def test_list_all(self, client: TestClient):
        book = make_book(client, total_copies=3)
        m1 = make_member(client, email="m1@example.com")
        m2 = make_member(client, email="m2@example.com")
        borrow(client, book["id"], m1["id"])
        borrow(client, book["id"], m2["id"])
        r = client.get("/api/borrowings")
        assert r.json()["total"] == 2

    def test_filter_by_status_active(self, client: TestClient):
        book = make_book(client, total_copies=2)
        m1 = make_member(client, email="m1@example.com")
        m2 = make_member(client, email="m2@example.com")
        rec1 = borrow(client, book["id"], m1["id"])
        borrow(client, book["id"], m2["id"])
        client.put(f"/api/borrowings/{rec1['id']}/return")
        r = client.get("/api/borrowings", params={"status": "active"})
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["status"] == "active"

    def test_filter_by_member_id(self, client: TestClient):
        book = make_book(client, total_copies=2)
        m1 = make_member(client, email="m1@example.com")
        m2 = make_member(client, email="m2@example.com")
        borrow(client, book["id"], m1["id"])
        borrow(client, book["id"], m2["id"])
        r = client.get("/api/borrowings", params={"member_id": m1["id"]})
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["member_id"] == m1["id"]

    def test_filter_by_book_id(self, client: TestClient):
        book1 = make_book(client, title="B1")
        book2 = make_book(client, title="B2")
        m1 = make_member(client, email="m1@example.com")
        m2 = make_member(client, email="m2@example.com")
        borrow(client, book1["id"], m1["id"])
        borrow(client, book2["id"], m2["id"])
        r = client.get("/api/borrowings", params={"book_id": book1["id"]})
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["book_id"] == book1["id"]


class TestOverdue:
    def test_overdue_endpoint_marks_and_returns_overdue(self, client: TestClient, db: Session):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])

        # Backdate due_date to yesterday
        record = db.query(BorrowingRecord).filter(BorrowingRecord.id == rec["id"]).first()
        record.due_date = date.today() - timedelta(days=1)
        db.commit()

        r = client.get("/api/borrowings/overdue")
        assert r.status_code == 200
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["status"] == "overdue"

    def test_on_time_borrow_not_in_overdue(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.get("/api/borrowings/overdue")
        assert r.json()["total"] == 0

    def test_returned_not_in_overdue(self, client: TestClient, db: Session):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])

        record = db.query(BorrowingRecord).filter(BorrowingRecord.id == rec["id"]).first()
        record.due_date = date.today() - timedelta(days=2)
        db.commit()

        client.put(f"/api/borrowings/{rec['id']}/return")
        r = client.get("/api/borrowings/overdue")
        assert r.json()["total"] == 0


class TestGetBorrowing:
    def test_get_existing(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        rec = borrow(client, book["id"], member["id"])
        r = client.get(f"/api/borrowings/{rec['id']}")
        assert r.status_code == 200
        assert r.json()["id"] == rec["id"]

    def test_get_nonexistent_returns_404(self, client: TestClient):
        assert client.get("/api/borrowings/9999").status_code == 404
