import axios from "axios";

const api = axios.create({
  baseURL: process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000",
});

// ── Types ──────────────────────────────────────────────────────────────

export interface Book {
  id: number;
  title: string;
  author: string;
  isbn: string | null;
  genre: string | null;
  published_year: number | null;
  total_copies: number;
  available_copies: number;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface Member {
  id: number;
  name: string;
  email: string;
  phone: string | null;
  address: string | null;
  is_active: boolean;
  is_deleted: boolean;
  created_at: string;
  updated_at: string;
}

export interface BorrowingRecord {
  id: number;
  book_id: number;
  member_id: number;
  borrowed_at: string;
  due_date: string;
  returned_at: string | null;
  status: "active" | "returned" | "overdue";
  fine_amount: string;
  book: Book;
  member: Member;
  created_at: string;
  updated_at: string;
}

export interface ListResponse<T> {
  items: T[];
  total: number;
  skip: number;
  limit: number;
}

// ── Books ──────────────────────────────────────────────────────────────

export const getBooks = (params?: { skip?: number; limit?: number; search?: string }) =>
  api.get<ListResponse<Book>>("/api/books", { params }).then((r) => r.data);

export const getBook = (id: number) =>
  api.get<Book>(`/api/books/${id}`).then((r) => r.data);

export const createBook = (data: Omit<Book, "id" | "available_copies" | "is_deleted" | "created_at" | "updated_at">) =>
  api.post<Book>("/api/books", data).then((r) => r.data);

export const updateBook = (id: number, data: Partial<Book>) =>
  api.put<Book>(`/api/books/${id}`, data).then((r) => r.data);

export const deleteBook = (id: number) =>
  api.delete(`/api/books/${id}`);

// ── Members ───────────────────────────────────────────────────────────

export const getMembers = (params?: { skip?: number; limit?: number; search?: string }) =>
  api.get<ListResponse<Member>>("/api/members", { params }).then((r) => r.data);

export const getMember = (id: number) =>
  api.get<Member>(`/api/members/${id}`).then((r) => r.data);

export const createMember = (data: Pick<Member, "name" | "email" | "phone" | "address">) =>
  api.post<Member>("/api/members", data).then((r) => r.data);

export const updateMember = (id: number, data: Partial<Member>) =>
  api.put<Member>(`/api/members/${id}`, data).then((r) => r.data);

export const deleteMember = (id: number) =>
  api.delete(`/api/members/${id}`);

export const getMemberBorrowings = (memberId: number, params?: { skip?: number; limit?: number }) =>
  api.get<ListResponse<BorrowingRecord>>(`/api/members/${memberId}/borrowings`, { params }).then((r) => r.data);

// ── Borrowings ────────────────────────────────────────────────────────

export const getBorrowings = (params?: {
  skip?: number;
  limit?: number;
  status?: "active" | "returned" | "overdue";
  member_id?: number;
  book_id?: number;
}) => api.get<ListResponse<BorrowingRecord>>("/api/borrowings", { params }).then((r) => r.data);

export const borrowBook = (data: { book_id: number; member_id: number }) =>
  api.post<BorrowingRecord>("/api/borrowings", data).then((r) => r.data);

export const returnBook = (borrowingId: number) =>
  api.put<BorrowingRecord>(`/api/borrowings/${borrowingId}/return`).then((r) => r.data);

export const getOverdueBorrowings = (params?: { skip?: number; limit?: number }) =>
  api.get<ListResponse<BorrowingRecord>>("/api/borrowings/overdue", { params }).then((r) => r.data);
