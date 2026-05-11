"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import type { Member } from "@/lib/api";

const schema = z.object({
  name: z.string().min(1, "Required"),
  email: z.string().email("Invalid email"),
  phone: z.string().optional(),
  address: z.string().optional(),
  is_active: z.boolean().optional(),
});

type FormValues = z.infer<typeof schema>;

interface Props {
  initial: Member | null;
  onClose: () => void;
  onSave: (data: Partial<Member>) => Promise<void>;
}

export default function MemberModal({ initial, onClose, onSave }: Props) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<FormValues>({
    resolver: zodResolver(schema),
    defaultValues: initial
      ? { name: initial.name, email: initial.email, phone: initial.phone ?? "", address: initial.address ?? "", is_active: initial.is_active }
      : {},
  });

  async function onSubmit(values: FormValues) {
    try {
      await onSave(values as any);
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
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-6">
        <h2 className="text-xl font-bold mb-4">{initial ? "Edit Member" : "Add Member"}</h2>
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-3">
          <Field label="Name" error={errors.name?.message}>
            <input {...register("name")} className="input" />
          </Field>
          <Field label="Email" error={errors.email?.message}>
            <input {...register("email")} type="email" className="input" />
          </Field>
          <Field label="Phone (optional)" error={errors.phone?.message}>
            <input {...register("phone")} className="input" />
          </Field>
          <Field label="Address (optional)" error={errors.address?.message}>
            <textarea {...register("address")} className="input" rows={2} />
          </Field>
          {initial && (
            <label className="flex items-center gap-2 text-sm">
              <input {...register("is_active")} type="checkbox" />
              Active member
            </label>
          )}
          <div className="flex justify-end gap-3 pt-2">
            <button type="button" onClick={onClose} className="px-4 py-2 border rounded-lg text-gray-600 hover:bg-gray-50">
              Cancel
            </button>
            <button type="submit" disabled={isSubmitting} className="px-4 py-2 bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 disabled:opacity-50">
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
