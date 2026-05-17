"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import Link from "next/link";
import { useState } from "react";
import "./globals.css";
import ErrorBoundary from "@/components/ErrorBoundary";

export default function RootLayout({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient());

  return (
    <html lang="en">
      <body className="bg-gray-50 min-h-screen">
        <QueryClientProvider client={queryClient}>
          <nav className="bg-indigo-700 text-white px-6 py-3 flex gap-6 items-center shadow">
            <Link href="/" className="font-bold text-lg tracking-wide">Library</Link>
            <Link href="/books" className="hover:underline">Books</Link>
            <Link href="/members" className="hover:underline">Members</Link>
            <Link href="/borrowings" className="hover:underline">Borrowings</Link>
          </nav>
          <main className="max-w-6xl mx-auto px-4 py-8">
            <ErrorBoundary>{children}</ErrorBoundary>
          </main>
        </QueryClientProvider>
      </body>
    </html>
  );
}
