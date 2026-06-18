// Data hooks built on TanStack Query. Each wraps a service call and exposes
// loading/error/data plus mutations that invalidate the right cache keys.

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { aiApi, authApi, noteApi, notebookApi, tokens, userApi } from "./api";
import type { Note, Notebook, Page, Profile, TokenPair } from "./types";

export function useLogin() {
  return useMutation({
    mutationFn: async (vars: { email: string; password: string }) => {
      const { data } = await authApi.post<TokenPair>("/auth/login", vars);
      tokens.set(data.access_token, data.refresh_token);
      return data;
    },
  });
}

export function useRegister() {
  return useMutation({
    mutationFn: async (vars: {
      email: string;
      password: string;
      native_language: string;
    }) => {
      const { data } = await authApi.post("/auth/register", vars);
      tokens.set(data.tokens.access_token, data.tokens.refresh_token);
      return data;
    },
  });
}

export function useProfile() {
  return useQuery({
    queryKey: ["profile"],
    queryFn: async () => (await userApi.get<Profile>("/users/me")).data,
    retry: false,
  });
}

export function useNotebooks() {
  return useQuery({
    queryKey: ["notebooks"],
    queryFn: async () =>
      (await notebookApi.get<Page<Notebook>>("/notebooks?limit=100")).data,
  });
}

export function useCreateNotebook() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: {
      title: string;
      target_language: string;
      description?: string;
    }) => (await notebookApi.post<Notebook>("/notebooks", vars)).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notebooks"] }),
  });
}

export function useNotes(notebookId: string, query: string) {
  return useQuery({
    queryKey: ["notes", notebookId, query],
    queryFn: async () => {
      const params = new URLSearchParams({ notebook_id: notebookId, limit: "100" });
      if (query) params.set("q", query);
      return (await noteApi.get<Page<Note>>(`/notes?${params.toString()}`)).data;
    },
  });
}

export function useCreateNote(notebookId: string) {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: async (vars: Partial<Note> & { term: string }) =>
      (await noteApi.post<Note>("/notes", { notebook_id: notebookId, ...vars })).data,
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notes", notebookId] }),
  });
}

export function useExplain() {
  return useMutation({
    mutationFn: async (vars: {
      term: string;
      target_language: string;
      native_language: string;
    }) => (await aiApi.post("/ai/explain", vars)).data,
  });
}
