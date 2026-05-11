"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import type { Book } from "@/lib/api";

const schema = z.object({
  title: z.string().min(1, "Required"),
  author: z.string().min(1, "Required"),
  isbn: z.string().optional(),
  genre: z.string().optional(),
  published_year: z.coerce.number().int().min(1000).max(new Date().getFullYear()).optional().or(z.literal("")),
  total_copies: z.coerce.number().int().min(1, "At least 1 copy"),
});

type FormValues = z.infer<typeof schema>;

interface Props {
  initial: Book | null;
  onClose: () => void;
  onSave: (data: Partial<Book>) => Promise<void>;
}

export default function BookModal({ initial, onClose, onSave }: Props) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: initial
      ? {
          title: initial.title,
          author: initial.author,
          isbn: initial.isbn ?? "",
          genre: initial.genre ?? "",
          published_year: initial.published_year ?? "",
          total_copies: initial.total_copies,
        }
      : { total_copies: 1 },
  });

  async function onSubmit(values: FormValues) {
    try {
      await onSave({
        ...values,
        isbn: values.isbn || undefined,
        genre: values.genre || undefined,
        published_year: values.published_year ? Number(values.published_year) : undefined,
      } as any);
    } catch (e: any) {
      const detail = e.response?.data?.detail;
      if (Array.isArray(detail)) {
        alert(detail.map((d: any) => d.msg).join("\n"));
      } else {
        alert(detail ?? e.message ?? "Save failed");
      }
    }
  }

  return (
    <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-lg p-6">
        <h2 className="text-xl font-bold mb-4">{initial ? "Edit Book" : "Add Book"}</h2>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
          <Field label="Title" error={errors.title?.message}>
            <input {...register("title")} className="input" />
          </Field>
          <Field label="Author" error={errors.author?.message}>
            <input {...register("author")} className="input" />
          </Field>
          <div className="grid grid-cols-2 gap-3">
            <Field label="ISBN (optional)" error={errors.isbn?.message}>
              <input {...register("isbn")} className="input" />
            </Field>
            <Field label="Genre (optional)" error={errors.genre?.message}>
              <input {...register("genre")} className="input" />
            </Field>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <Field label="Published Year" error={errors.published_year?.message}>
              <input {...register("published_year")} type="number" className="input" />
            </Field>
            <Field label="Total Copies" error={errors.total_copies?.message}>
              <input {...register("total_copies")} type="number" className="input" />
            </Field>
          </div>
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={onClose} className="px-4 py-2 border rounded-lg text-gray-600 hover:bg-gray-50">
              Cancel
            </button>
            <button type="submit" disabled={isSubmitting} className="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:opacity-50">
              {isSubmitting ? "Saving…" : "Save"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

function Field({ label, error, children }: { label: string; error?: string; children: React.ReactNode }) {
  return (
    <div>
      <label className="block text-sm font-medium text-gray-700 mb-1">{label}</label>
      {children}
      {error && <p className="text-xs text-red-500 mt-1">{error}</p>}
    </div>
  );
}
