"""Unit tests for book endpoints and book_service business logic."""
import pytest
from fastapi.testclient import TestClient

from tests.conftest import borrow, make_book, make_member


class TestCreateBook:
    def test_create_minimal(self, client: TestClient):
        r = client.post("/api/books", json={"title": "Dune", "author": "Frank Herbert", "total_copies": 1})
        assert r.status_code == 201
        data = r.json()
        assert data["title"] == "Dune"
        assert data["author"] == "Frank Herbert"
        assert data["total_copies"] == 1
        assert data["available_copies"] == 1
        assert data["is_deleted"] is False

    def test_create_with_all_fields(self, client: TestClient):
        r = client.post("/api/books", json={
            "title": "1984",
            "author": "George Orwell",
            "isbn": "978-0451524935",
            "genre": "Dystopian",
            "published_year": 1949,
            "total_copies": 5,
        })
        assert r.status_code == 201
        data = r.json()
        assert data["isbn"] == "978-0451524935"
        assert data["available_copies"] == 5

    def test_available_copies_equals_total_on_create(self, client: TestClient):
        r = client.post("/api/books", json={"title": "T", "author": "A", "total_copies": 4})
        assert r.json()["available_copies"] == 4

    def test_create_duplicate_isbn_returns_409(self, client: TestClient):
        client.post("/api/books", json={"title": "A", "author": "B", "isbn": "111", "total_copies": 1})
        r = client.post("/api/books", json={"title": "C", "author": "D", "isbn": "111", "total_copies": 1})
        assert r.status_code == 409

    def test_create_missing_title_returns_422(self, client: TestClient):
        r = client.post("/api/books", json={"author": "No Title", "total_copies": 1})
        assert r.status_code == 422

    def test_create_zero_copies_returns_422(self, client: TestClient):
        r = client.post("/api/books", json={"title": "T", "author": "A", "total_copies": 0})
        assert r.status_code == 422

    def test_create_future_published_year_returns_422(self, client: TestClient):
        r = client.post("/api/books", json={"title": "T", "author": "A", "total_copies": 1, "published_year": 9999})
        assert r.status_code == 422

    def test_create_invalid_isbn_returns_422(self, client: TestClient):
        r = client.post("/api/books", json={"title": "T", "author": "A", "total_copies": 1, "isbn": "BAD!@#ISBN"})
        assert r.status_code == 422


class TestGetBook:
    def test_get_existing(self, client: TestClient):
        book = make_book(client)
        r = client.get(f"/api/books/{book['id']}")
        assert r.status_code == 200
        assert r.json()["id"] == book["id"]

    def test_get_nonexistent_returns_404(self, client: TestClient):
        r = client.get("/api/books/9999")
        assert r.status_code == 404

    def test_get_deleted_returns_404(self, client: TestClient):
        book = make_book(client)
        client.delete(f"/api/books/{book['id']}")
        r = client.get(f"/api/books/{book['id']}")
        assert r.status_code == 404


class TestListBooks:
    def test_list_empty(self, client: TestClient):
        r = client.get("/api/books")
        assert r.status_code == 200
        assert r.json()["total"] == 0
        assert r.json()["items"] == []

    def test_list_returns_all(self, client: TestClient):
        make_book(client, title="Book A", author="Auth A")
        make_book(client, title="Book B", author="Auth B")
        r = client.get("/api/books")
        assert r.json()["total"] == 2

    def test_search_by_title(self, client: TestClient):
        make_book(client, title="Python Programming", author="Guido")
        make_book(client, title="Java in Action", author="James")
        r = client.get("/api/books", params={"search": "python"})
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["title"] == "Python Programming"

    def test_search_by_author(self, client: TestClient):
        make_book(client, title="Some Book", author="Martin Fowler")
        make_book(client, title="Other Book", author="Kent Beck")
        r = client.get("/api/books", params={"search": "fowler"})
        assert r.json()["total"] == 1

    def test_pagination_skip(self, client: TestClient):
        for i in range(5):
            make_book(client, title=f"Book {i}", author="A")
        r = client.get("/api/books", params={"skip": 3, "limit": 10})
        assert len(r.json()["items"]) == 2

    def test_deleted_books_not_listed(self, client: TestClient):
        book = make_book(client)
        client.delete(f"/api/books/{book['id']}")
        r = client.get("/api/books")
        assert r.json()["total"] == 0


class TestUpdateBook:
    def test_update_title(self, client: TestClient):
        book = make_book(client, title="Old Title")
        r = client.put(f"/api/books/{book['id']}", json={"title": "New Title"})
        assert r.status_code == 200
        assert r.json()["title"] == "New Title"

    def test_update_total_copies_increases_available(self, client: TestClient):
        book = make_book(client, total_copies=2)
        r = client.put(f"/api/books/{book['id']}", json={"total_copies": 5})
        data = r.json()
        assert data["total_copies"] == 5
        assert data["available_copies"] == 5

    def test_update_total_copies_below_borrowed_returns_400(self, client: TestClient):
        book = make_book(client, total_copies=3)
        member = make_member(client)
        borrow(client, book["id"], member["id"])  # 1 copy borrowed → available=2
        # Trying to set total_copies=0 is a 422 from Pydantic
        # Trying to set total_copies=1 while 1 is borrowed should be fine (1 borrowed, 1 total)
        # Trying to set total_copies to less than borrowed count should fail
        member2 = make_member(client, email="m2@example.com")
        borrow(client, book["id"], member2["id"])  # 2 copies borrowed
        r = client.put(f"/api/books/{book['id']}", json={"total_copies": 1})
        assert r.status_code == 400

    def test_update_duplicate_isbn_returns_409(self, client: TestClient):
        make_book(client, title="A", isbn="ISBN-001")
        book2 = make_book(client, title="B", isbn="ISBN-002")
        r = client.put(f"/api/books/{book2['id']}", json={"isbn": "ISBN-001"})
        assert r.status_code == 409

    def test_update_nonexistent_returns_404(self, client: TestClient):
        r = client.put("/api/books/9999", json={"title": "Ghost"})
        assert r.status_code == 404


class TestDeleteBook:
    def test_delete_soft_deletes(self, client: TestClient):
        book = make_book(client)
        r = client.delete(f"/api/books/{book['id']}")
        assert r.status_code == 204
        assert client.get(f"/api/books/{book['id']}").status_code == 404

    def test_delete_with_active_borrowing_returns_400(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.delete(f"/api/books/{book['id']}")
        assert r.status_code == 400

    def test_delete_nonexistent_returns_404(self, client: TestClient):
        r = client.delete("/api/books/9999")
        assert r.status_code == 404
