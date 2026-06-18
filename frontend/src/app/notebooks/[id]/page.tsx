"use client";

import { useState } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useCreateNote, useNotes } from "@/lib/hooks";

export default function NotebookDetailPage() {
  const params = useParams<{ id: string }>();
  const notebookId = params.id;

  const [query, setQuery] = useState("");
  const notes = useNotes(notebookId, query);
  const create = useCreateNote(notebookId);

  const [term, setTerm] = useState("");
  const [translation, setTranslation] = useState("");
  const [explanation, setExplanation] = useState("");

  async function add() {
    if (!term.trim()) return;
    await create.mutateAsync({
      term: term.trim(),
      translation: translation.trim() || undefined,
      explanation: explanation.trim() || undefined,
    });
    setTerm("");
    setTranslation("");
    setExplanation("");
  }

  return (
    <main className="mx-auto max-w-2xl px-6 py-10">
      <Link href="/notebooks" className="text-sm text-accent underline">
        ← All notebooks
      </Link>

      <h1 className="mb-6 mt-4 font-serif text-3xl text-accent">Notes</h1>

      <input
        className="mb-8 w-full rounded border border-ink/20 bg-white px-3 py-2"
        placeholder="Search your notes…"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
      />

      <section className="mb-10 rounded border border-ink/15 bg-white p-4">
        <h2 className="mb-3 font-serif text-lg">Add a note</h2>
        <input
          className="mb-2 w-full rounded border border-ink/20 px-3 py-2"
          placeholder="Word or expression"
          value={term}
          onChange={(e) => setTerm(e.target.value)}
        />
        <input
          className="mb-2 w-full rounded border border-ink/20 px-3 py-2"
          placeholder="Translation"
          value={translation}
          onChange={(e) => setTranslation(e.target.value)}
        />
        <textarea
          className="mb-3 w-full rounded border border-ink/20 px-3 py-2"
          placeholder="Your explanation"
          value={explanation}
          onChange={(e) => setExplanation(e.target.value)}
        />
        <button onClick={add} className="rounded bg-accent px-4 py-2 text-paper">
          Save note
        </button>
      </section>

      {notes.isLoading && <p className="text-ink/50">Loading…</p>}
      {notes.data?.items.length === 0 && (
        <p className="text-ink/50">No notes match. Add one above.</p>
      )}

      <ul className="space-y-4">
        {notes.data?.items.map((n) => (
          <li key={n.id} className="rounded border border-ink/15 bg-white px-4 py-3">
            <div className="flex items-baseline justify-between">
              <span className="font-serif text-lg">{n.term}</span>
              {n.translation && (
                <span className="text-sm text-ink/50">{n.translation}</span>
              )}
            </div>
            {n.explanation && (
              <p className="mt-1 text-sm text-ink/70">{n.explanation}</p>
            )}
            {n.tags.length > 0 && (
              <div className="mt-2 flex flex-wrap gap-1">
                {n.tags.map((t) => (
                  <span
                    key={t}
                    className="rounded bg-accentSoft/30 px-2 py-0.5 text-xs text-accent"
                  >
                    {t}
                  </span>
                ))}
              </div>
            )}
          </li>
        ))}
      </ul>
    </main>
  );
}
