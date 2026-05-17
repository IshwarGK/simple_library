"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { borrowBook, getBorrowings, returnBook, type BorrowingRecord } from "@/lib/api";
import BorrowModal from "@/components/modals/BorrowModal";
import ConfirmDialog from "@/components/ConfirmDialog";
import ToastContainer from "@/components/Toast";
import DataTable, { type Column } from "@/components/DataTable";
import { useToast } from "@/hooks/useToast";

type StatusFilter = "all" | "active" | "returned" | "overdue";

const STATUS_BADGE: Record<BorrowingRecord["status"], string> = {
  active: "bg-sky-100 text-sky-800",
  returned: "bg-green-100 text-green-800",
  overdue: "bg-red-100 text-red-700",
};

function isDueSoon(dueDate: string) {
  const diff = (new Date(dueDate).getTime() - Date.now()) / 86400000;
  return diff >= 0 && diff <= 2;
}

export default function BorrowingsPage() {
  const qc = useQueryClient();
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [skip, setSkip] = useState(0);
  const limit = 20;
  const [showModal, setShowModal] = useState(false);
  const [confirmReturnId, setConfirmReturnId] = useState<number | null>(null);
  const [returningId, setReturningId] = useState<number | null>(null);
  const { toasts, addToast, dismiss } = useToast();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["borrowings", skip, statusFilter],
    queryFn: () =>
      getBorrowings({
        skip,
        limit,
        status: statusFilter === "all" ? undefined : statusFilter,
      }),
  });

  const returnMutation = useMutation({
    mutationFn: (id: number) => {
      setReturningId(id);
      return returnBook(id);
    },
    onSuccess: () => {
      setReturningId(null);
      qc.invalidateQueries({ queryKey: ["borrowings"] });
      addToast("Book returned.", "success");
    },
    onError: (e: any) => {
      setReturningId(null);
      addToast(e.response?.data?.detail ?? "Return failed", "error");
    },
  });

  const columns: Column<BorrowingRecord>[] = [
    { header: "ID", render: (r) => r.id },
    { header: "Book", render: (r) => <span className="font-medium">{r.book.title}</span> },
    { header: "Member", render: (r) => r.member.name },
    { header: "Borrowed", render: (r) => new Date(r.borrowed_at).toLocaleDateString() },
    {
      header: "Due Date",
      render: (r) => {
        const dueSoon = r.status === "active" && isDueSoon(r.due_date);
        const overdue = r.status === "overdue";
        return (
          <span className={`font-medium ${overdue ? "text-red-600" : dueSoon ? "text-orange-500" : ""}`}>
            {r.due_date}
            {dueSoon && <span className="ml-1 text-xs">(soon)</span>}
          </span>
        );
      },
    },
    { header: "Returned", render: (r) => r.returned_at ? new Date(r.returned_at).toLocaleDateString() : "—" },
    {
      header: "Status",
      render: (r) => (
        <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${STATUS_BADGE[r.status]}`}>
          {r.status}
        </span>
      ),
    },
    { header: "Fine", render: (r) => parseFloat(r.fine_amount) > 0 ? `$${r.fine_amount}` : "—" },
    {
      header: "Actions",
      render: (r) =>
        r.status !== "returned" ? (
          <button
            onClick={() => setConfirmReturnId(r.id)}
            disabled={returningId === r.id}
            className="text-sky-600 hover:underline disabled:opacity-40 disabled:cursor-not-allowed"
          >
            {returningId === r.id ? "Returning…" : "Return"}
          </button>
        ) : null,
    },
  ];

  return (
    <div>
      <ToastContainer toasts={toasts} dismiss={dismiss} />

      <div className="flex items-center justify-between mb-4">
        <h1 className="text-2xl font-bold text-gray-800">Borrowings</h1>
        <button
          onClick={() => setShowModal(true)}
          className="bg-sky-600 text-white px-4 py-2 rounded-lg hover:bg-sky-700"
        >
          + Borrow Book
        </button>
      </div>

      <div className="flex gap-2 mb-4">
        {(["all", "active", "overdue", "returned"] as StatusFilter[]).map((s) => (
          <button
            key={s}
            onClick={() => { setStatusFilter(s); setSkip(0); }}
            className={`px-3 py-1 rounded-full text-sm font-medium border ${statusFilter === s ? "bg-indigo-600 text-white border-indigo-600" : "border-gray-300 text-gray-600 hover:bg-gray-50"}`}
          >
            {s.charAt(0).toUpperCase() + s.slice(1)}
          </button>
        ))}
      </div>

      {isLoading ? (
        <p className="text-gray-500">Loading…</p>
      ) : isError ? (
        <p className="text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          Failed to load borrowings. Please try refreshing the page.
        </p>
      ) : (
        <>
          <DataTable
            columns={columns}
            rows={data?.items ?? []}
            keyFn={(r) => r.id}
            emptyMessage="No borrowing records found."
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

      {confirmReturnId !== null && (
        <ConfirmDialog
          message="Mark this book as returned?"
          confirmLabel="Return"
          onConfirm={() => {
            returnMutation.mutate(confirmReturnId);
            setConfirmReturnId(null);
          }}
          onCancel={() => setConfirmReturnId(null)}
        />
      )}

      {showModal && (
        <BorrowModal
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            try {
              await borrowBook(payload);
              qc.invalidateQueries({ queryKey: ["borrowings"] });
              qc.invalidateQueries({ queryKey: ["books"] });
              setShowModal(false);
              addToast("Book borrowed successfully.", "success");
            } catch (e: any) {
              const detail = e.response?.data?.detail;
              const msg = Array.isArray(detail)
                ? detail.map((d: any) => d.msg).join(", ")
                : (detail ?? e.message ?? "Borrow failed");
              addToast(msg, "error");
            }
          }}
        />
      )}
    </div>
  );
}
