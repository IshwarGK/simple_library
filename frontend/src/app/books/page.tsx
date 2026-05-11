"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { createBook, deleteBook, getBooks, updateBook, type Book } from "@/lib/api";
import BookModal from "@/components/modals/BookModal";

export default function BooksPage() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [skip, setSkip] = useState(0);
  const limit = 20;
  const [editTarget, setEditTarget] = useState<Book | null>(null);
  const [showModal, setShowModal] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["books", skip, search],
    queryFn: () => getBooks({ skip, limit, search: search || undefined }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteBook,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["books"] }),
    onError: (e: any) => alert(e.response?.data?.detail ?? "Delete failed"),
  });

  function openCreate() {
    setEditTarget(null);
    setShowModal(true);
  }

  function openEdit(book: Book) {
    setEditTarget(book);
    setShowModal(true);
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold text-gray-800">Books</h1>
        <button onClick={openCreate} className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700">
          + Add Book
        </button>
      </div>

      <input
        className="border rounded-lg px-3 py-2 mb-4 w-full max-w-sm"
        placeholder="Search by title, author, or ISBN…"
        value={search}
        onChange={(e) => { setSearch(e.target.value); setSkip(0); }}
      />

      {isLoading ? (
        <p className="text-gray-500">Loading…</p>
      ) : (
        <>
          <div className="overflow-x-auto rounded-xl shadow">
            <table className="min-w-full bg-white text-sm">
              <thead className="bg-gray-100 text-gray-600 uppercase text-xs">
                <tr>
                  {["ID", "Title", "Author", "ISBN", "Genre", "Year", "Copies", "Available", "Actions"].map((h) => (
                    <th key={h} className="px-4 py-3 text-left">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data?.items.map((b) => (
                  <tr key={b.id} className="border-t hover:bg-gray-50">
                    <td className="px-4 py-3">{b.id}</td>
                    <td className="px-4 py-3 font-medium">{b.title}</td>
                    <td className="px-4 py-3">{b.author}</td>
                    <td className="px-4 py-3">{b.isbn ?? "—"}</td>
                    <td className="px-4 py-3">{b.genre ?? "—"}</td>
                    <td className="px-4 py-3">{b.published_year ?? "—"}</td>
                    <td className="px-4 py-3">{b.total_copies}</td>
                    <td className="px-4 py-3">
                      <span className={b.available_copies === 0 ? "text-red-600 font-semibold" : "text-green-700"}>
                        {b.available_copies}
                      </span>
                    </td>
                    <td className="px-4 py-3 space-x-2">
                      <button onClick={() => openEdit(b)} className="text-indigo-600 hover:underline">Edit</button>
                      <button
                        onClick={() => { if (confirm("Delete this book?")) deleteMutation.mutate(b.id); }}
                        className="text-red-500 hover:underline"
                      >
                        Delete
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="flex items-center gap-4 mt-4 text-sm text-gray-600">
            <button disabled={skip === 0} onClick={() => setSkip(Math.max(0, skip - limit))} className="disabled:opacity-40">
              ← Prev
            </button>
            <span>{skip + 1}–{Math.min(skip + limit, data?.total ?? 0)} of {data?.total ?? 0}</span>
            <button
              disabled={skip + limit >= (data?.total ?? 0)}
              onClick={() => setSkip(skip + limit)}
              className="disabled:opacity-40"
            >
              Next →
            </button>
          </div>
        </>
      )}

      {showModal && (
        <BookModal
          initial={editTarget}
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            if (editTarget) {
              await updateBook(editTarget.id, payload);
            } else {
              await createBook(payload as any);
            }
            qc.invalidateQueries({ queryKey: ["books"] });
            setShowModal(false);
          }}
        />
      )}
    </div>
  );
}
