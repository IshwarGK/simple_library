"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { borrowBook, getBorrowings, returnBook, type BorrowingRecord } from "@/lib/api";
import BorrowModal from "@/components/modals/BorrowModal";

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

  const { data, isLoading } = useQuery({
    queryKey: ["borrowings", skip, statusFilter],
    queryFn: () =>
      getBorrowings({
        skip,
        limit,
        status: statusFilter === "all" ? undefined : statusFilter,
      }),
  });

  const returnMutation = useMutation({
    mutationFn: returnBook,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["borrowings"] }),
    onError: (e: any) => alert(e.response?.data?.detail ?? "Return failed"),
  });

  return (
    <div>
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
      ) : (
        <>
          <div className="overflow-x-auto rounded-xl shadow">
            <table className="min-w-full bg-white text-sm">
              <thead className="bg-gray-100 text-gray-600 uppercase text-xs">
                <tr>
                  {["ID", "Book", "Member", "Borrowed", "Due Date", "Returned", "Status", "Fine", "Actions"].map((h) => (
                    <th key={h} className="px-4 py-3 text-left">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data?.items.map((r) => {
                  const dueSoon = r.status === "active" && isDueSoon(r.due_date);
                  const overdue = r.status === "overdue";
                  return (
                    <tr key={r.id} className="border-t hover:bg-gray-50">
                      <td className="px-4 py-3">{r.id}</td>
                      <td className="px-4 py-3 font-medium">{r.book.title}</td>
                      <td className="px-4 py-3">{r.member.name}</td>
                      <td className="px-4 py-3">{new Date(r.borrowed_at).toLocaleDateString()}</td>
                      <td className={`px-4 py-3 font-medium ${overdue ? "text-red-600" : dueSoon ? "text-orange-500" : ""}`}>
                        {r.due_date}
                        {dueSoon && <span className="ml-1 text-xs">(soon)</span>}
                      </td>
                      <td className="px-4 py-3">{r.returned_at ? new Date(r.returned_at).toLocaleDateString() : "—"}</td>
                      <td className="px-4 py-3">
                        <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${STATUS_BADGE[r.status]}`}>
                          {r.status}
                        </span>
                      </td>
                      <td className="px-4 py-3">{parseFloat(r.fine_amount) > 0 ? `$${r.fine_amount}` : "—"}</td>
                      <td className="px-4 py-3">
                        {r.status !== "returned" && (
                          <button
                            onClick={() => { if (confirm("Mark as returned?")) returnMutation.mutate(r.id); }}
                            className="text-sky-600 hover:underline"
                          >
                            Return
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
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
        <BorrowModal
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            await borrowBook(payload);
            qc.invalidateQueries({ queryKey: ["borrowings"] });
            qc.invalidateQueries({ queryKey: ["books"] });
            setShowModal(false);
          }}
        />
      )}
    </div>
  );
}
