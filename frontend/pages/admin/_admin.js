// Shared admin utilities

export const API = "/api/admin";
export const AUTH_API = "/api/auth";

export function getToken() {
  return localStorage.getItem("admin_token");
}

export function requireAdminAuth() {
  if (!getToken()) location.replace("login.html");
}

export async function apiFetch(path, options = {}) {
  const token = getToken();
  const res = await fetch(path, {
    method: options.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  if (res.status === 401) { logout(); return null; }
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw Object.assign(new Error(err.detail ?? "Erro na API"), { status: res.status });
  }
  if (res.status === 204) return null;
  return res.json();
}

export function logout() {
  localStorage.removeItem("admin_token");
  location.replace("login.html");
}

export function toast(msg, type = "ok") {
  let el = document.getElementById("__toast");
  if (!el) {
    el = document.createElement("div");
    el.id = "__toast";
    el.className = "toast";
    document.body.appendChild(el);
  }
  el.textContent = msg;
  el.style.background = type === "error" ? "#991b1b" : "var(--c-preto)";
  el.classList.add("show");
  clearTimeout(el._t);
  el._t = setTimeout(() => el.classList.remove("show"), 3000);
}

/** Escapa texto antes de usar em innerHTML (nomes/e-mails de clientes são entrada não confiável). */
export function esc(v) {
  return String(v ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}

export function formatBRL(v) {
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(v);
}

export function statusBadge(status) {
  const map = {
    pending: ["gray", "Pendente"], paid: ["green", "Pago"],
    cancelled: ["red", "Cancelado"], refunded: ["blue", "Reembolsado"],
  };
  const [cls, label] = map[status] ?? ["gray", status];
  return `<span class="badge badge--${cls}">${label}</span>`;
}

// Sidebar injection
export function renderSidebar(active) {
  const nav = [
    ["index.html", "📊", "Dashboard"],
    ["products.html", "💍", "Produtos"],
    ["categories.html", "🏷️", "Categorias"],
    ["coupons.html", "🎟️", "Cupons"],
    ["orders.html", "📦", "Pedidos"],
    ["newsletter.html", "📧", "Newsletter"],
  ];
  return `
    <aside class="admin-sidebar">
      <div class="admin-sidebar__logo">Demo <span>Admin</span></div>
      <nav class="admin-nav">
        ${nav.map(([href, icon, label]) =>
          `<a href="${href}" class="${href === active ? "active" : ""}"><span>${icon}</span> <span>${label}</span></a>`
        ).join("")}
      </nav>
      <div class="admin-sidebar__logout">
        <button id="logout-btn">Sair</button>
      </div>
    </aside>`;
}

export function initLogout() {
  document.getElementById("logout-btn")?.addEventListener("click", logout);
}
