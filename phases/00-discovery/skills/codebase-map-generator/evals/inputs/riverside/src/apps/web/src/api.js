const BASE = import.meta.env.VITE_API_URL || "http://localhost:4000";
export async function api(path, opts = {}) {
  const token = localStorage.getItem("token");
  const res = await fetch(`${BASE}${path}`, { ...opts, headers: { ...(opts.headers || {}), Authorization: `Bearer ${token}` } });
  if (!res.ok) throw new Error(`API ${res.status}`);
  return res.json();
}
