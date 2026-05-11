"use client";

import { useQuery } from "@tanstack/react-query";
import { getBorrowings, getBooks, getMembers, getOverdueBorrowings } from "@/lib/api";

function StatCard({ label, value, color }: { label: string; value: number | string; color: string }) {
  return (
    <div className={`rounded-xl shadow p-6 text-white ${color}`}>
      <p className="text-sm font-medium opacity-80">{label}</p>
      <p className="text-4xl font-bold mt-1">{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  const { data: books } = useQuery({ queryKey: ["books"], queryFn: () => getBooks({ limit: 1 }) });
  const { data: members } = useQuery({ queryKey: ["members"], queryFn: () => getMembers({ limit: 1 }) });
  const { data: active } = useQuery({
    queryKey: ["borrowings", "active"],
    queryFn: () => getBorrowings({ status: "active", limit: 1 }),
  });
  const { data: overdue } = useQuery({
    queryKey: ["borrowings", "overdue"],
    queryFn: () => getOverdueBorrowings({ limit: 1 }),
  });

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-800 mb-6">Dashboard</h1>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
        <StatCard label="Total Books" value={books?.total ?? "—"} color="bg-indigo-600" />
        <StatCard label="Members" value={members?.total ?? "—"} color="bg-emerald-600" />
        <StatCard label="Active Borrows" value={active?.total ?? "—"} color="bg-sky-600" />
        <StatCard label="Overdue" value={overdue?.total ?? "—"} color="bg-rose-600" />
      </div>
    </div>
  );
}
