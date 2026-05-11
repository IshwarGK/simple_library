#!/usr/bin/env python3
"""
Sample client demonstrating all core library API operations.

Usage:
    pip install requests
    python scripts/sample_client.py [--base-url http://localhost:8000]
"""

import argparse
import json
import sys

import requests

BASE_URL = "http://localhost:8000"


def pretty(label: str, response: requests.Response) -> dict:
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"  {response.request.method} {response.url}  →  {response.status_code}")
    print(f"{'='*60}")
    try:
        data = response.json()
        print(json.dumps(data, indent=2))
        return data
    except Exception:
        print(response.text)
        return {}


def main(base: str) -> None:
    s = requests.Session()
    s.headers.update({"Content-Type": "application/json"})

    # ── Health check ────────────────────────────────────────────────
    r = s.get(f"{base}/api/health")
    pretty("Health check", r)
    assert r.status_code == 200, "Backend is not reachable"

    # ── Create books ─────────────────────────────────────────────────
    r = s.post(f"{base}/api/books", json={
        "title": "The Pragmatic Programmer",
        "author": "David Thomas",
        "isbn": "978-0135957059",
        "genre": "Software Engineering",
        "published_year": 2019,
        "total_copies": 3,
    })
    book1 = pretty("Create book — The Pragmatic Programmer", r)
    assert r.status_code == 201
    book1_id = book1["id"]

    r = s.post(f"{base}/api/books", json={
        "title": "Clean Code",
        "author": "Robert C. Martin",
        "isbn": "978-0132350884",
        "total_copies": 2,
    })
    book2 = pretty("Create book — Clean Code", r)
    assert r.status_code == 201
    book2_id = book2["id"]

    # ── Duplicate ISBN → 409 ──────────────────────────────────────────
    r = s.post(f"{base}/api/books", json={
        "title": "Duplicate", "author": "Tester", "isbn": "978-0135957059", "total_copies": 1,
    })
    pretty("Attempt duplicate ISBN → expect 409", r)
    assert r.status_code == 409

    # ── Create members ───────────────────────────────────────────────
    r = s.post(f"{base}/api/members", json={
        "name": "Alice Smith", "email": "alice@example.com", "phone": "555-0100",
    })
    member1 = pretty("Create member — Alice", r)
    assert r.status_code == 201
    member1_id = member1["id"]

    r = s.post(f"{base}/api/members", json={
        "name": "Bob Jones", "email": "bob@example.com",
    })
    member2 = pretty("Create member — Bob", r)
    assert r.status_code == 201
    member2_id = member2["id"]

    # ── Duplicate email → 409 ────────────────────────────────────────
    r = s.post(f"{base}/api/members", json={"name": "Alice Duplicate", "email": "alice@example.com"})
    pretty("Attempt duplicate email → expect 409", r)
    assert r.status_code == 409

    # ── Borrow book ──────────────────────────────────────────────────
    r = s.post(f"{base}/api/borrowings", json={"book_id": book1_id, "member_id": member1_id})
    borrow1 = pretty("Alice borrows 'The Pragmatic Programmer'", r)
    assert r.status_code == 201
    borrow1_id = borrow1["id"]

    r = s.post(f"{base}/api/borrowings", json={"book_id": book2_id, "member_id": member1_id})
    borrow2 = pretty("Alice borrows 'Clean Code'", r)
    assert r.status_code == 201
    borrow2_id = borrow2["id"]

    r = s.post(f"{base}/api/borrowings", json={"book_id": book1_id, "member_id": member2_id})
    pretty("Bob borrows 'The Pragmatic Programmer'", r)
    assert r.status_code == 201

    # ── Duplicate active borrow → 409 ───────────────────────────────
    r = s.post(f"{base}/api/borrowings", json={"book_id": book1_id, "member_id": member1_id})
    pretty("Alice attempts to borrow same book again → expect 409", r)
    assert r.status_code == 409

    # ── List Alice's borrowings ──────────────────────────────────────
    r = s.get(f"{base}/api/members/{member1_id}/borrowings")
    pretty("Alice's active borrowings", r)

    # ── List all borrowings filtered by status ───────────────────────
    r = s.get(f"{base}/api/borrowings", params={"status": "active"})
    pretty("All active borrowings", r)

    # ── Search books ─────────────────────────────────────────────────
    r = s.get(f"{base}/api/books", params={"search": "pragmatic"})
    pretty("Search books for 'pragmatic'", r)

    # ── Update book ──────────────────────────────────────────────────
    r = s.put(f"{base}/api/books/{book1_id}", json={"genre": "Programming"})
    pretty("Update book genre", r)
    assert r.status_code == 200

    # ── Return a book ────────────────────────────────────────────────
    r = s.put(f"{base}/api/borrowings/{borrow1_id}/return")
    returned = pretty("Alice returns 'The Pragmatic Programmer'", r)
    assert r.status_code == 200
    assert returned["status"] == "returned"
    print(f"\n  Fine charged: ${returned['fine_amount']}")

    # ── Return same book again → 409 ─────────────────────────────────
    r = s.put(f"{base}/api/borrowings/{borrow1_id}/return")
    pretty("Return same book again → expect 409", r)
    assert r.status_code == 409

    # ── Check available copies incremented ──────────────────────────
    r = s.get(f"{base}/api/books/{book1_id}")
    book_detail = pretty("Book available_copies after return", r)
    print(f"\n  available_copies: {book_detail['available_copies']} / {book_detail['total_copies']}")

    # ── Overdue list ─────────────────────────────────────────────────
    r = s.get(f"{base}/api/borrowings/overdue")
    pretty("Current overdue borrowings", r)

    # ── Delete book with active borrow → 400 ────────────────────────
    r = s.delete(f"{base}/api/books/{book2_id}")
    pretty("Delete book with active borrow → expect 400", r)
    assert r.status_code == 400

    print("\n\nAll assertions passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-url", default=BASE_URL)
    args = parser.parse_args()
    main(args.base_url)
