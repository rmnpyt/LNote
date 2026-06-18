"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useLogin } from "@/lib/hooks";

export default function LoginPage() {
  const router = useRouter();
  const login = useLogin();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  async function submit() {
    try {
      await login.mutateAsync({ email, password });
      router.replace("/notebooks");
    } catch {
      /* error rendered below */
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center px-6">
      <h1 className="mb-1 font-serif text-3xl text-accent">LangNote</h1>
      <p className="mb-8 text-sm text-ink/60">Sign in to your notebook.</p>

      <label className="mb-2 text-sm">Email</label>
      <input
        className="mb-4 rounded border border-ink/20 bg-white px-3 py-2"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        type="email"
      />
      <label className="mb-2 text-sm">Password</label>
      <input
        className="mb-6 rounded border border-ink/20 bg-white px-3 py-2"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        type="password"
      />

      {login.isError && (
        <p className="mb-4 text-sm text-red-700">Invalid email or password.</p>
      )}

      <button
        onClick={submit}
        disabled={login.isPending}
        className="rounded bg-accent px-4 py-2 text-paper disabled:opacity-50"
      >
        {login.isPending ? "Signing in…" : "Sign in"}
      </button>

      <p className="mt-6 text-sm text-ink/60">
        New here?{" "}
        <Link className="text-accent underline" href="/register">
          Create an account
        </Link>
      </p>
    </main>
  );
}
