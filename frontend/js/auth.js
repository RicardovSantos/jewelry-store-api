import { login as apiLogin, register as apiRegister } from "./api.js";

const ACCESS_KEY  = "access_token";
const REFRESH_KEY = "refresh_token";

// ── Getters ────────────────────────────────────────────────────────────────

export function getToken()    { return localStorage.getItem(ACCESS_KEY); }
export function isLoggedIn()  { return !!getToken(); }

// ── Auth actions ───────────────────────────────────────────────────────────

export async function login(email, password) {
  const data = await apiLogin(email, password);
  localStorage.setItem(ACCESS_KEY,  data.access_token);
  localStorage.setItem(REFRESH_KEY, data.refresh_token);
  window.dispatchEvent(new Event("auth:changed"));
  return data;
}

export async function register(name, email, password) {
  const user = await apiRegister({ name, email, password });
  await login(email, password);
  return user;
}

export function logout() {
  localStorage.removeItem(ACCESS_KEY);
  localStorage.removeItem(REFRESH_KEY);
  window.dispatchEvent(new Event("auth:changed"));
}

// ── Guard — redireciona para login se não autenticado ──────────────────────

export function requireAuth(loginPath = "/pages/login.html") {
  if (!isLoggedIn()) {
    const root = document.documentElement.dataset.root ?? "";
    window.location.replace(root + loginPath.replace(/^\//, ""));
  }
}
