// All API traffic goes through the gateway service on a single base URL.
// The gateway reverse-proxies to the appropriate downstream service based on
// the path prefix:
//
//   /auth/**        → auth-service
//   /.well-known/** → auth-service  (JWKS)
//   /users/**       → user-service
//   /notebooks/**   → notebook-service
//   /notes/**       → note-service
//   /ai/**          → ai-service
//
// An interceptor attaches the access token and transparently refreshes it
// once on a 401 before retrying the original request.

import axios, { AxiosInstance, AxiosError } from "axios";

const GATEWAY_URL =
  process.env.NEXT_PUBLIC_GATEWAY_URL ?? "http://localhost:8000";

const ACCESS_KEY = "langnote.access";
const REFRESH_KEY = "langnote.refresh";

export const tokens = {
  get access() {
    return typeof window === "undefined" ? null : localStorage.getItem(ACCESS_KEY);
  },
  get refresh() {
    return typeof window === "undefined" ? null : localStorage.getItem(REFRESH_KEY);
  },
  set(access: string, refresh: string) {
    localStorage.setItem(ACCESS_KEY, access);
    localStorage.setItem(REFRESH_KEY, refresh);
  },
  clear() {
    localStorage.removeItem(ACCESS_KEY);
    localStorage.removeItem(REFRESH_KEY);
  },
};

async function refreshAccessToken(): Promise<boolean> {
  const refresh = tokens.refresh;
  if (!refresh) return false;
  try {
    const { data } = await axios.post(`${GATEWAY_URL}/auth/refresh`, {
      refresh_token: refresh,
    });
    tokens.set(data.access_token, data.refresh_token);
    return true;
  } catch {
    tokens.clear();
    return false;
  }
}

function build(baseURL: string): AxiosInstance {
  const instance = axios.create({ baseURL });

  instance.interceptors.request.use((config) => {
    const t = tokens.access;
    if (t) config.headers.Authorization = `Bearer ${t}`;
    return config;
  });

  instance.interceptors.response.use(
    (r) => r,
    async (error: AxiosError) => {
      const original = error.config as typeof error.config & { _retried?: boolean };
      if (error.response?.status === 401 && original && !original._retried) {
        original._retried = true;
        if (await refreshAccessToken()) {
          original.headers = original.headers ?? {};
          original.headers.Authorization = `Bearer ${tokens.access}`;
          return instance.request(original);
        }
      }
      return Promise.reject(error);
    }
  );

  return instance;
}

// A single gateway client is used for all unauthenticated requests (e.g. auth).
export const authApi = axios.create({ baseURL: GATEWAY_URL });

// Authenticated clients all hit the same gateway; the path prefix determines
// which downstream service receives the request.
export const userApi = build(GATEWAY_URL);
export const notebookApi = build(GATEWAY_URL);
export const noteApi = build(GATEWAY_URL);
export const aiApi = build(GATEWAY_URL);
