"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { createBook, deleteBook, getBooks, updateBook, type Book } from "@/lib/api";
import BookModal from "@/components/modals/BookModal";
import ConfirmDialog from "@/components/ConfirmDialog";
import ToastContainer from "@/components/Toast";
import DataTable, { type Column } from "@/components/DataTable";
import { useToast } from "@/hooks/useToast";

export default function BooksPage() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [skip, setSkip] = useState(0);
  const limit = 20;
  const [editTarget, setEditTarget] = useState<Book | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const { toasts, addToast, dismiss } = useToast();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["books", skip, search],
    queryFn: () => getBooks({ skip, limit, search: search || undefined }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteBook,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["books"] });
      addToast("Book deleted.", "success");
    },
    onError: (e: any) => addToast(e.response?.data?.detail ?? "Delete failed", "error"),
  });

  const columns: Column<Book>[] = [
    { header: "ID", render: (b) => b.id },
    { header: "Title", render: (b) => <span className="font-medium">{b.title}</span> },
    { header: "Author", render: (b) => b.author },
    { header: "ISBN", render: (b) => b.isbn ?? "—" },
    { header: "Genre", render: (b) => b.genre ?? "—" },
    { header: "Year", render: (b) => b.published_year ?? "—" },
    { header: "Copies", render: (b) => b.total_copies },
    {
      header: "Available",
      render: (b) => (
        <span className={b.available_copies === 0 ? "text-red-600 font-semibold" : "text-green-700"}>
          {b.available_copies}
        </span>
      ),
    },
    {
      header: "Actions",
      render: (b) => (
        <span className="space-x-2">
          <button onClick={() => { setEditTarget(b); setShowModal(true); }} className="text-indigo-600 hover:underline">
            Edit
          </button>
          <button onClick={() => setConfirmDeleteId(b.id)} className="text-red-500 hover:underline">
            Delete
          </button>
        </span>
      ),
    },
  ];

  return (
    <div>
      <ToastContainer toasts={toasts} dismiss={dismiss} />

      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold text-gray-800">Books</h1>
        <button
          onClick={() => { setEditTarget(null); setShowModal(true); }}
          className="bg-indigo-600 text-white px-4 py-2 rounded-lg hover:bg-indigo-700"
        >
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
      ) : isError ? (
        <p className="text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          Failed to load books. Please try refreshing the page.
        </p>
      ) : (
        <>
          <DataTable
            columns={columns}
            rows={data?.items ?? []}
            keyFn={(b) => b.id}
            emptyMessage="No books found."
          />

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

      {confirmDeleteId !== null && (
        <ConfirmDialog
          message="Delete this book? This action cannot be undone."
          confirmLabel="Delete"
          onConfirm={() => {
            deleteMutation.mutate(confirmDeleteId);
            setConfirmDeleteId(null);
          }}
          onCancel={() => setConfirmDeleteId(null)}
        />
      )}

      {showModal && (
        <BookModal
          initial={editTarget}
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            try {
              if (editTarget) {
                await updateBook(editTarget.id, payload);
                addToast("Book updated.", "success");
              } else {
                await createBook(payload as any);
                addToast("Book created.", "success");
              }
              qc.invalidateQueries({ queryKey: ["books"] });
              setShowModal(false);
            } catch (e: any) {
              const detail = e.response?.data?.detail;
              const msg = Array.isArray(detail)
                ? detail.map((d: any) => d.msg).join(", ")
                : (detail ?? e.message ?? "Save failed");
              addToast(msg, "error");
            }
          }}
        />
      )}
    </div>
  );
}
