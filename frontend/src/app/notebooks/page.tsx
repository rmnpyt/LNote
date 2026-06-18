"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { tokens } from "@/lib/api";
import { useCreateNotebook, useNotebooks, useProfile } from "@/lib/hooks";

export default function NotebooksPage() {
  const router = useRouter();
  const profile = useProfile();
  const notebooks = useNotebooks();
  const create = useCreateNotebook();

  const [title, setTitle] = useState("");
  const [target, setTarget] = useState("fr");

  function logout() {
    tokens.clear();
    router.replace("/login");
  }

  async function add() {
    if (!title.trim()) return;
    await create.mutateAsync({ title: title.trim(), target_language: target });
    setTitle("");
  }

  return (
    <main className="mx-auto max-w-2xl px-6 py-10">
      <header className="mb-8 flex items-baseline justify-between">
        <h1 className="font-serif text-3xl text-accent">Your notebooks</h1>
        <button onClick={logout} className="text-sm text-ink/50 underline">
          Sign out
        </button>
      </header>

      {profile.data && (
        <p className="mb-6 text-sm text-ink/60">
          Native language: {profile.data.native_language}
          {profile.data.is_premium ? " · Premium" : " · Free"}
        </p>
      )}

      <div className="mb-8 flex gap-2">
        <input
          className="flex-1 rounded border border-ink/20 bg-white px-3 py-2"
          placeholder="New notebook title"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
        />
        <input
          className="w-20 rounded border border-ink/20 bg-white px-3 py-2"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
          placeholder="fr"
        />
        <button onClick={add} className="rounded bg-accent px-4 py-2 text-paper">
          Add
        </button>
      </div>

      {notebooks.isLoading && <p className="text-ink/50">Loading…</p>}
      {notebooks.data?.items.length === 0 && (
        <p className="text-ink/50">No notebooks yet. Create your first above.</p>
      )}

      <ul className="space-y-3">
        {notebooks.data?.items.map((nb) => (
          <li key={nb.id}>
            <Link
              href={`/notebooks/${nb.id}`}
              className="block rounded border border-ink/15 bg-white px-4 py-3 hover:border-accentSoft"
            >
              <span className="font-serif text-lg">{nb.title}</span>
              <span className="ml-2 text-sm text-ink/50">→ {nb.target_language}</span>
            </Link>
          </li>
        ))}
      </ul>
    </main>
  );
}
