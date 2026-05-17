"use client";

import type { Toast, ToastVariant } from "@/hooks/useToast";

const VARIANT_CLASSES: Record<ToastVariant, string> = {
  error: "bg-red-600 text-white",
  success: "bg-green-600 text-white",
  info: "bg-gray-800 text-white",
};

interface Props {
  toasts: Toast[];
  dismiss: (id: number) => void;
}

export default function ToastContainer({ toasts, dismiss }: Props) {
  if (toasts.length === 0) return null;

  return (
    <div className="fixed bottom-4 right-4 z-[100] flex flex-col gap-2 w-80">
      {toasts.map((t) => (
        <div
          key={t.id}
          className={`flex items-start justify-between gap-3 rounded-lg px-4 py-3 shadow-lg text-sm ${VARIANT_CLASSES[t.variant]}`}
        >
          <span>{t.message}</span>
          <button onClick={() => dismiss(t.id)} className="shrink-0 opacity-70 hover:opacity-100">
            ✕
          </button>
        </div>
      ))}
    </div>
  );
}
