"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { createMember, deleteMember, getMembers, updateMember, type Member } from "@/lib/api";
import MemberModal from "@/components/modals/MemberModal";
import ConfirmDialog from "@/components/ConfirmDialog";
import ToastContainer from "@/components/Toast";
import DataTable, { type Column } from "@/components/DataTable";
import { useToast } from "@/hooks/useToast";

export default function MembersPage() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [skip, setSkip] = useState(0);
  const limit = 20;
  const [editTarget, setEditTarget] = useState<Member | null>(null);
  const [showModal, setShowModal] = useState(false);
  const [confirmDeleteId, setConfirmDeleteId] = useState<number | null>(null);
  const { toasts, addToast, dismiss } = useToast();

  const { data, isLoading, isError } = useQuery({
    queryKey: ["members", skip, search],
    queryFn: () => getMembers({ skip, limit, search: search || undefined }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteMember,
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["members"] });
      addToast("Member deleted.", "success");
    },
    onError: (e: any) => addToast(e.response?.data?.detail ?? "Delete failed", "error"),
  });

  const columns: Column<Member>[] = [
    { header: "ID", render: (m) => m.id },
    { header: "Name", render: (m) => <span className="font-medium">{m.name}</span> },
    { header: "Email", render: (m) => m.email },
    { header: "Phone", render: (m) => m.phone ?? "—" },
    {
      header: "Status",
      render: (m) => (
        <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${m.is_active ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-500"}`}>
          {m.is_active ? "Active" : "Inactive"}
        </span>
      ),
    },
    {
      header: "Actions",
      render: (m) => (
        <span className="space-x-2">
          <button
            onClick={() => { setEditTarget(m); setShowModal(true); }}
            className="text-emerald-600 hover:underline"
          >
            Edit
          </button>
          <button onClick={() => setConfirmDeleteId(m.id)} className="text-red-500 hover:underline">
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
        <h1 className="text-2xl font-bold text-gray-800">Members</h1>
        <button
          onClick={() => { setEditTarget(null); setShowModal(true); }}
          className="bg-emerald-600 text-white px-4 py-2 rounded-lg hover:bg-emerald-700"
        >
          + Add Member
        </button>
      </div>

      <input
        className="border rounded-lg px-3 py-2 mb-4 w-full max-w-sm"
        placeholder="Search by name or email…"
        value={search}
        onChange={(e) => { setSearch(e.target.value); setSkip(0); }}
      />

      {isLoading ? (
        <p className="text-gray-500">Loading…</p>
      ) : isError ? (
        <p className="text-red-600 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
          Failed to load members. Please try refreshing the page.
        </p>
      ) : (
        <>
          <DataTable
            columns={columns}
            rows={data?.items ?? []}
            keyFn={(m) => m.id}
            emptyMessage="No members found."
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
          message="Delete this member? This action cannot be undone."
          confirmLabel="Delete"
          onConfirm={() => {
            deleteMutation.mutate(confirmDeleteId);
            setConfirmDeleteId(null)}
          }
          onCancel={() => setConfirmDeleteId(null)}
        />
      )}

      {showModal && (
        <MemberModal
          initial={editTarget}
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            try {
              if (editTarget) {
                await updateMember(editTarget.id, payload);
                addToast("Member updated.", "success");
              } else {
                await createMember(payload as any);
                addToast("Member created.", "success");
              }
              qc.invalidateQueries({ queryKey: ["members"] });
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
