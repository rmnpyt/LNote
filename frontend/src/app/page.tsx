"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { tokens } from "@/lib/api";

export default function Home() {
  const router = useRouter();
  useEffect(() => {
    router.replace(tokens.access ? "/notebooks" : "/login");
  }, [router]);
  return (
    <main className="flex min-h-screen items-center justify-center">
      <p className="text-accent">Loading your notebook…</p>
    </main>
  );
}
