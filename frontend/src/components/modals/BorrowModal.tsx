"use client";

import { useQuery } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { getBooks, getMembers } from "@/lib/api";

const schema = z.object({
  book_id: z.coerce.number().int().min(1, "Select a book"),
  member_id: z.coerce.number().int().min(1, "Select a member"),
});

type FormValues = z.infer<typeof schema>;

interface Props {
  onClose: () => void;
  onSave: (data: { book_id: number; member_id: number }) => Promise<void>;
}

export default function BorrowModal({ onClose, onSave }: Props) {
  const { data: books } = useQuery({ queryKey: ["books", "all"], queryFn: () => getBooks({ limit: 100 }) });
  const { data: members } = useQuery({ queryKey: ["members", "all"], queryFn: () => getMembers({ limit: 100 }) });

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({ resolver: zodResolver(schema) });

  async function onSubmit(values: FormValues) {
    try {
      await onSave(values);
    } catch (e: any) {
      const detail = e.response?.data?.detail;
      if (Array.isArray(detail)) {
        alert(detail.map((d: any) => d.msg).join("\n"));
      } else {
        alert(detail ?? e.message ?? "Borrow failed");
      }
    }
  }

  const availableBooks = books?.items.filter((b) => b.available_copies > 0) ?? [];
  const activeMembers = members?.items.filter((m) => m.is_active) ?? [];

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-6">
        <h2 className="text-xl font-bold mb-4">Borrow a Book</h2>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Book</label>
            <select {...register("book_id")} className="input">
              <option value="">Select a book…</option>
              {availableBooks.map((b) => (
                <option key={b.id} value={b.id}>
                  {b.title} — {b.author} ({b.available_copies} available)
                </option>
              ))}
            </select>
            {errors.book_id && <p className="text-xs text-red-500 mt-1">{errors.book_id.message}</p>}
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Member</label>
            <select {...register("member_id")} className="input">
              <option value="">Select a member…</option>
              {activeMembers.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.name} ({m.email})
                </option>
              ))}
            </select>
            {errors.member_id && <p className="text-xs text-red-500 mt-1">{errors.member_id.message}</p>}
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={onClose} className="px-4 py-2 border rounded-lg text-gray-600 hover:bg-gray-50">
              Cancel
            </button>
            <button type="submit" disabled={isSubmitting} className="px-4 py-2 bg-sky-600 text-white rounded-lg hover:bg-sky-700 disabled:opacity-50">
              {isSubmitting ? "Processing…" : "Borrow"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
