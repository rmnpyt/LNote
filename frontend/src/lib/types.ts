export interface TokenPair {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface Profile {
  id: string;
  email: string;
  native_language: string;
  onboarding_complete: boolean;
  is_premium: boolean;
  created_at: string;
}

export interface Notebook {
  id: string;
  owner_id: string;
  title: string;
  target_language: string;
  description: string | null;
  created_at: string;
  updated_at: string;
}

export interface Note {
  id: string;
  notebook_id: string;
  owner_id: string;
  term: string;
  explanation: string | null;
  example: string | null;
  translation: string | null;
  category: string | null;
  tags: string[];
  created_at: string;
  updated_at: string;
}

export interface Page<T> {
  items: T[];
  total: number;
  limit: number;
  offset: number;
}
