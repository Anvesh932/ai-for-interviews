// Always same-origin: the Vite dev server proxies /api/* to the backend
// (see vite.config.ts). The proxy target is server-side configuration
// (BACKEND_PROXY_TARGET) and must never be read in client code.
export const API_BASE = "/api";

export interface Health {
  status: string;
}

export interface Readiness {
  status: string;
  checks: { mysql: string; chroma: string };
  checked_in_ms: number;
}

export async function fetchHealth(): Promise<Health> {
  const res = await fetch(`${API_BASE}/health`);
  if (!res.ok) throw new Error(`health returned ${res.status}`);
  return res.json();
}

export async function fetchReadiness(): Promise<Readiness> {
  const res = await fetch(`${API_BASE}/ready`);
  if (!res.ok) throw new Error(`ready returned ${res.status}`);
  return res.json();
}
