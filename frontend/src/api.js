// Backend ile konuşan tek yer (API adaptörü). Sahibi: Ahmet İlker (WBS-4.2).
const BASE = import.meta.env.VITE_API_URL || "";

export const auth = {
  get token() { return localStorage.getItem("token"); },
  set(token) { token ? localStorage.setItem("token", token) : localStorage.removeItem("token"); },
};

async function request(path, { method = "GET", json, body, headers = {} } = {}) {
  const h = { ...headers };
  if (auth.token) h.Authorization = `Bearer ${auth.token}`;
  if (json !== undefined) { h["Content-Type"] = "application/json"; body = JSON.stringify(json); }
  let res;
  try { res = await fetch(BASE + path, { method, headers: h, body }); } catch {
    throw new Error("Sunucuya ulaşılamadı. İnternet bağlantınızı kontrol edip tekrar deneyin.");
  }
  if (res.status === 401 && auth.token) { // oturum süresi doldu
    auth.set(null);
    window.location.assign("/login");
  }
  if (!res.ok) {
    let msg = res.status === 422 ? "Bazı bilgiler eksik veya hatalı, kontrol edin." : `Bir sorun oluştu (${res.status}). Tekrar deneyin.`;
    try { const d = await res.json(); if (typeof d.detail === "string") msg = d.detail; } catch { /* boş */ }
    throw new Error(msg);
  }
  return res.status === 204 ? null : res.json();
}

export const api = {
  register: (email, password) => request("/api/auth/register", { method: "POST", json: { email, password } }),
  login: async (email, password) => {
    const form = new URLSearchParams({ username: email, password });
    const data = await request("/api/auth/login", { method: "POST", body: form });
    auth.set(data.access_token);
  },
  me: () => request("/api/auth/me"),
  commonIngredients: () => request("/api/ingredients/common"),
  searchIngredients: (q) => request(`/api/ingredients/search?q=${encodeURIComponent(q)}`),
  recognize: (file) => { const fd = new FormData(); fd.append("photo", file, "photo"); return request("/api/recognize", { method: "POST", body: fd }); },
  match: (ingredients) => request("/api/recipes/match", { method: "POST", json: { ingredients } }),
  recipe: (id) => request(`/api/recipes/${id}`),
  translate: (id) => request(`/api/recipes/${id}/translate`, { method: "POST" }),
  adminRecipes: (q) => request(`/api/admin/recipes?q=${encodeURIComponent(q)}`),
  saveRecipe: (id, json) => request(`/api/admin/recipes${id ? `/${id}` : ""}`, { method: id ? "PUT" : "POST", json }),
  deleteRecipe: (id) => request(`/api/admin/recipes/${id}`, { method: "DELETE" }),
  favorites: () => request("/api/favorites"),
  addFavorite: (id) => request(`/api/favorites/${id}`, { method: "PUT" }),
  removeFavorite: (id) => request(`/api/favorites/${id}`, { method: "DELETE" }),
};
