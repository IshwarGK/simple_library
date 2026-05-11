"""Unit tests for member endpoints and member_service business logic."""
import pytest
from fastapi.testclient import TestClient

from tests.conftest import borrow, make_book, make_member


class TestCreateMember:
    def test_create_minimal(self, client: TestClient):
        r = client.post("/api/members", json={"name": "Alice", "email": "alice@example.com"})
        assert r.status_code == 201
        data = r.json()
        assert data["name"] == "Alice"
        assert data["email"] == "alice@example.com"
        assert data["is_active"] is True
        assert data["is_deleted"] is False

    def test_create_with_all_fields(self, client: TestClient):
        r = client.post("/api/members", json={
            "name": "Bob",
            "email": "bob@example.com",
            "phone": "555-0101",
            "address": "123 Main St",
        })
        assert r.status_code == 201
        data = r.json()
        assert data["phone"] == "555-0101"
        assert data["address"] == "123 Main St"

    def test_duplicate_email_returns_409(self, client: TestClient):
        client.post("/api/members", json={"name": "Alice", "email": "alice@example.com"})
        r = client.post("/api/members", json={"name": "Alice2", "email": "alice@example.com"})
        assert r.status_code == 409

    def test_invalid_email_returns_422(self, client: TestClient):
        r = client.post("/api/members", json={"name": "Test", "email": "not-an-email"})
        assert r.status_code == 422

    def test_missing_name_returns_422(self, client: TestClient):
        r = client.post("/api/members", json={"email": "x@example.com"})
        assert r.status_code == 422


class TestGetMember:
    def test_get_existing(self, client: TestClient):
        member = make_member(client)
        r = client.get(f"/api/members/{member['id']}")
        assert r.status_code == 200
        assert r.json()["id"] == member["id"]

    def test_get_nonexistent_returns_404(self, client: TestClient):
        r = client.get("/api/members/9999")
        assert r.status_code == 404

    def test_get_deleted_returns_404(self, client: TestClient):
        member = make_member(client)
        client.delete(f"/api/members/{member['id']}")
        assert client.get(f"/api/members/{member['id']}").status_code == 404


class TestListMembers:
    def test_list_empty(self, client: TestClient):
        r = client.get("/api/members")
        assert r.json()["total"] == 0

    def test_list_returns_all(self, client: TestClient):
        make_member(client, email="a@example.com")
        make_member(client, email="b@example.com")
        assert client.get("/api/members").json()["total"] == 2

    def test_search_by_name(self, client: TestClient):
        make_member(client, name="Alice Smith", email="alice@example.com")
        make_member(client, name="Bob Jones", email="bob@example.com")
        r = client.get("/api/members", params={"search": "alice"})
        assert r.json()["total"] == 1
        assert r.json()["items"][0]["name"] == "Alice Smith"

    def test_search_by_email(self, client: TestClient):
        make_member(client, email="alice@example.com")
        make_member(client, email="bob@example.com")
        r = client.get("/api/members", params={"search": "bob@"})
        assert r.json()["total"] == 1

    def test_deleted_not_listed(self, client: TestClient):
        member = make_member(client)
        client.delete(f"/api/members/{member['id']}")
        assert client.get("/api/members").json()["total"] == 0

    def test_pagination(self, client: TestClient):
        for i in range(5):
            make_member(client, email=f"user{i}@example.com")
        r = client.get("/api/members", params={"skip": 3, "limit": 10})
        assert len(r.json()["items"]) == 2


class TestUpdateMember:
    def test_update_name(self, client: TestClient):
        member = make_member(client)
        r = client.put(f"/api/members/{member['id']}", json={"name": "Updated Name"})
        assert r.status_code == 200
        assert r.json()["name"] == "Updated Name"

    def test_update_email(self, client: TestClient):
        member = make_member(client, email="old@example.com")
        r = client.put(f"/api/members/{member['id']}", json={"email": "new@example.com"})
        assert r.json()["email"] == "new@example.com"

    def test_update_duplicate_email_returns_409(self, client: TestClient):
        make_member(client, email="taken@example.com")
        m2 = make_member(client, email="other@example.com")
        r = client.put(f"/api/members/{m2['id']}", json={"email": "taken@example.com"})
        assert r.status_code == 409

    def test_deactivate_member(self, client: TestClient):
        member = make_member(client)
        r = client.put(f"/api/members/{member['id']}", json={"is_active": False})
        assert r.json()["is_active"] is False

    def test_update_nonexistent_returns_404(self, client: TestClient):
        r = client.put("/api/members/9999", json={"name": "Ghost"})
        assert r.status_code == 404


class TestDeleteMember:
    def test_delete_soft_deletes(self, client: TestClient):
        member = make_member(client)
        r = client.delete(f"/api/members/{member['id']}")
        assert r.status_code == 204
        assert client.get(f"/api/members/{member['id']}").status_code == 404

    def test_delete_with_active_borrow_returns_400(self, client: TestClient):
        book = make_book(client)
        member = make_member(client)
        borrow(client, book["id"], member["id"])
        r = client.delete(f"/api/members/{member['id']}")
        assert r.status_code == 400

    def test_delete_nonexistent_returns_404(self, client: TestClient):
        r = client.delete("/api/members/9999")
        assert r.status_code == 404


class TestMemberBorrowings:
    def test_member_borrowings_list(self, client: TestClient):
        book1 = make_book(client, title="B1")
        book2 = make_book(client, title="B2")
        member = make_member(client)
        borrow(client, book1["id"], member["id"])
        borrow(client, book2["id"], member["id"])
        r = client.get(f"/api/members/{member['id']}/borrowings")
        assert r.status_code == 200
        assert r.json()["total"] == 2

    def test_member_borrowings_nonexistent_member_returns_404(self, client: TestClient):
        r = client.get("/api/members/9999/borrowings")
        assert r.status_code == 404
