/**
 * Centralized API Client for DAKSH 2.0.
 * - Reads VITE_API_BASE_URL (defaults to http://localhost:8000 in dev)
 * - Automatically attaches JWT Bearer token
 * - Automatically refreshes expired access tokens once on 401
 */

export const API_BASE =
  import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const TOKEN_STORAGE_KEY = 'daksh_tokens';

export function getStoredTokens() {
  try {
    const raw = localStorage.getItem(TOKEN_STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export function setStoredTokens(tokens) {
  if (!tokens) {
    localStorage.removeItem(TOKEN_STORAGE_KEY);
    return;
  }
  localStorage.setItem(TOKEN_STORAGE_KEY, JSON.stringify(tokens));
}

async function refreshAccessToken() {
  const tokens = getStoredTokens();
  if (!tokens?.refresh_token) return null;

  try {
    const res = await fetch(`${API_BASE}/api/auth/refresh`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: tokens.refresh_token }),
    });
    if (!res.ok) {
      setStoredTokens(null);
      return null;
    }
    const fresh = await res.json();
    setStoredTokens(fresh);
    return fresh;
  } catch {
    return null;
  }
}

export async function apiFetch(path, options = {}) {
  const tokens = getStoredTokens();
  const headers = new Headers(options.headers || {});

  if (tokens?.access_token && !headers.has('Authorization')) {
    headers.set('Authorization', `Bearer ${tokens.access_token}`);
  }
  if (!(options.body instanceof FormData) && !headers.has('Content-Type') && options.body) {
    headers.set('Content-Type', 'application/json');
  }

  let res = await fetch(`${API_BASE}${path}`, { ...options, headers });

  if (res.status === 401 && tokens?.refresh_token && !options._retried) {
    const fresh = await refreshAccessToken();
    if (fresh?.access_token) {
      headers.set('Authorization', `Bearer ${fresh.access_token}`);
      res = await fetch(`${API_BASE}${path}`, { ...options, headers, _retried: true });
    }
  }

  return res;
}

export async function apiJson(path, options = {}) {
  const res = await apiFetch(path, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const message = data.detail || data.message || `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
}
