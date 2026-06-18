"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useRegister } from "@/lib/hooks";

const LANGUAGES = [
  ["en", "English"],
  ["es", "Spanish"],
  ["fr", "French"],
  ["de", "German"],
  ["it", "Italian"],
  ["pt", "Portuguese"],
  ["ja", "Japanese"],
  ["zh", "Chinese"],
];

export default function RegisterPage() {
  const router = useRouter();
  const register = useRegister();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [nativeLanguage, setNativeLanguage] = useState("en");

  async function submit() {
    try {
      await register.mutateAsync({ email, password, native_language: nativeLanguage });
      router.replace("/notebooks");
    } catch {
      /* error rendered below */
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center px-6">
      <h1 className="mb-1 font-serif text-3xl text-accent">Create your notebook</h1>
      <p className="mb-8 text-sm text-ink/60">
        Pick your native language — we’ll translate into it.
      </p>

      <label className="mb-2 text-sm">Email</label>
      <input
        className="mb-4 rounded border border-ink/20 bg-white px-3 py-2"
        value={email}
        onChange={(e) => setEmail(e.target.value)}
        type="email"
      />
      <label className="mb-2 text-sm">Password</label>
      <input
        className="mb-4 rounded border border-ink/20 bg-white px-3 py-2"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        type="password"
        placeholder="At least 8 characters"
      />
      <label className="mb-2 text-sm">Native language</label>
      <select
        className="mb-6 rounded border border-ink/20 bg-white px-3 py-2"
        value={nativeLanguage}
        onChange={(e) => setNativeLanguage(e.target.value)}
      >
        {LANGUAGES.map(([code, name]) => (
          <option key={code} value={code}>
            {name}
          </option>
        ))}
      </select>

      {register.isError && (
        <p className="mb-4 text-sm text-red-700">
          Could not create the account. The email may already be in use.
        </p>
      )}

      <button
        onClick={submit}
        disabled={register.isPending}
        className="rounded bg-accent px-4 py-2 text-paper disabled:opacity-50"
      >
        {register.isPending ? "Creating…" : "Create account"}
      </button>

      <p className="mt-6 text-sm text-ink/60">
        Already have an account?{" "}
        <Link className="text-accent underline" href="/login">
          Sign in
        </Link>
      </p>
    </main>
  );
}
