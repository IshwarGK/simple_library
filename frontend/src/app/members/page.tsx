"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState } from "react";
import { createMember, deleteMember, getMembers, updateMember, type Member } from "@/lib/api";
import MemberModal from "@/components/modals/MemberModal";

export default function MembersPage() {
  const qc = useQueryClient();
  const [search, setSearch] = useState("");
  const [skip, setSkip] = useState(0);
  const limit = 20;
  const [editTarget, setEditTarget] = useState<Member | null>(null);
  const [showModal, setShowModal] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ["members", skip, search],
    queryFn: () => getMembers({ skip, limit, search: search || undefined }),
  });

  const deleteMutation = useMutation({
    mutationFn: deleteMember,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["members"] }),
    onError: (e: any) => alert(e.response?.data?.detail ?? "Delete failed"),
  });

  return (
    <div>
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
      ) : (
        <>
          <div className="overflow-x-auto rounded-xl shadow">
            <table className="min-w-full bg-white text-sm">
              <thead className="bg-gray-100 text-gray-600 uppercase text-xs">
                <tr>
                  {["ID", "Name", "Email", "Phone", "Status", "Actions"].map((h) => (
                    <th key={h} className="px-4 py-3 text-left">{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {data?.items.map((m) => (
                  <tr key={m.id} className="border-t hover:bg-gray-50">
                    <td className="px-4 py-3">{m.id}</td>
                    <td className="px-4 py-3 font-medium">{m.name}</td>
                    <td className="px-4 py-3">{m.email}</td>
                    <td className="px-4 py-3">{m.phone ?? "—"}</td>
                    <td className="px-4 py-3">
                      <span className={`px-2 py-0.5 rounded-full text-xs font-semibold ${m.is_active ? "bg-green-100 text-green-800" : "bg-gray-100 text-gray-500"}`}>
                        {m.is_active ? "Active" : "Inactive"}
                      </span>
                    </td>
                    <td className="px-4 py-3 space-x-2">
                      <button
                        onClick={() => { setEditTarget(m); setShowModal(true); }}
                        className="text-emerald-600 hover:underline"
                      >
                        Edit
                      </button>
                      <button
                        onClick={() => { if (confirm("Delete this member?")) deleteMutation.mutate(m.id); }}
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
        <MemberModal
          initial={editTarget}
          onClose={() => setShowModal(false)}
          onSave={async (payload) => {
            if (editTarget) {
              await updateMember(editTarget.id, payload);
            } else {
              await createMember(payload as any);
            }
            qc.invalidateQueries({ queryKey: ["members"] });
            setShowModal(false);
          }}
        />
      )}
    </div>
  );
}
