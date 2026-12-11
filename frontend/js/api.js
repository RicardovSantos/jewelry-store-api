import { products, categories, collections } from "./data/seed.js";

const SOURCE = "api"; // "seed" | "api"
const API_BASE = "/api";

// ─── Catálogo ────────────────────────────────────────────────────────────────

export async function getCategories() {
  if (SOURCE === "seed") return categories;
  const r = await _fetch("/categories");
  return r;
}

export async function getCollections() {
  if (SOURCE === "seed") return collections;
  return _fetch("/collections");
}

/**
 * @param {Object} filters
 * @param {string}  [filters.category]    - slug da categoria
 * @param {string}  [filters.collection]  - slug da coleção
 * @param {boolean} [filters.waterproof]  - somente à prova d'água
 * @param {string}  [filters.q]           - busca por nome
 * @param {string}  [filters.sort]        - "price_asc"|"price_desc"|"newest"
 * @param {number}  [filters.page]        - página (1-indexed)
 * @param {number}  [filters.pageSize]    - itens por página (padrão 12)
 */
export async function getProducts(filters = {}) {
  if (SOURCE === "seed") return filterSeed(products, filters);
  const { pageSize, ...rest } = filters;
  const params = { ...rest, ...(pageSize != null ? { page_size: pageSize } : {}) };
  const qs = new URLSearchParams(
    Object.fromEntries(Object.entries(params).filter(([, v]) => v != null))
  ).toString();
  const data = await _fetch(`/products?${qs}`);
  return {
    ...data,
    totalPages: data.total_pages,
    pageSize: data.page_size,
    items: (data.items ?? []).map(_normalizeProduct),
  };
}

export async function getProduct(slug) {
  if (SOURCE === "seed") {
    const p = products.find((x) => x.slug === slug);
    return p ?? null;
  }
  const p = await _fetch(`/products/${slug}`);
  return _normalizeProduct(p);
}

/** Normaliza produto da API (snake_case) para o formato esperado pelos componentes (camelCase) */
function _normalizeProduct(p) {
  if (!p) return p;
  return {
    ...p,
    compareAtPrice: p.compare_at_price ?? p.compareAtPrice ?? null,
    isNew:         p.is_new         ?? p.isNew         ?? false,
    isBestseller:  p.is_bestseller  ?? p.isBestseller  ?? false,
    isWaterproof:  p.is_waterproof  ?? p.isWaterproof  ?? false,
    // images pode ser array de objetos {url,alt} ou array de strings (seed)
    images: (p.images ?? []).map(img => (typeof img === "string" ? img : img?.url ?? "")),
  };
}

// ─── Auth ────────────────────────────────────────────────────────────────────

export async function login(email, password) {
  return _fetch("/auth/login", { method: "POST", body: { email, password } });
}

export async function register(data) {
  return _fetch("/auth/register", { method: "POST", body: data });
}

export async function getMe() {
  return _fetch("/auth/me");
}

// ─── Endereços ───────────────────────────────────────────────────────────────

export async function getAddresses() {
  return _fetch("/addresses");
}

export async function createAddress(data) {
  return _fetch("/addresses", { method: "POST", body: data });
}

export async function deleteAddress(id) {
  return _fetch(`/addresses/${id}`, { method: "DELETE" });
}

// ─── Pedidos ─────────────────────────────────────────────────────────────────

// O token do pedido (capacidade de ler/pagar SÓ aquele pedido) fica em sessionStorage.
const _orderKey = (id) => `order_token_${id}`;
const _orderHeaders = (id) => {
  const t = sessionStorage.getItem(_orderKey(id));
  return t ? { "X-Order-Token": t } : {};
};

export async function createOrder(payload) {
  const order = await _fetch("/orders", { method: "POST", body: payload });
  if (order.order_token) sessionStorage.setItem(_orderKey(order.id), order.order_token);
  return order;
}

export async function getOrder(id) {
  return _fetch(`/orders/${id}`, { headers: _orderHeaders(id) });
}

export async function initiatePayment(orderId, method) {
  return _fetch(`/orders/${orderId}/pay`, { method: "POST", body: { method }, headers: _orderHeaders(orderId) });
}

export async function validateCoupon(code, orderTotal) {
  return _fetch("/coupons/validate", { method: "POST", body: { code, order_total: orderTotal } });
}

// ─── Newsletter ───────────────────────────────────────────────────────────────

export async function subscribeNewsletter(email) {
  return _fetch("/newsletter", { method: "POST", body: { email } });
}

export async function sendContact(name, email, message) {
  return _fetch("/contact", { method: "POST", body: { name, email, message } });
}

// ─── Helpers internos ─────────────────────────────────────────────────────────

async function _fetch(path, options = {}) {
  const token = localStorage.getItem("access_token");
  const res = await fetch(`${API_BASE}${path}`, {
    method: options.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers ?? {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw Object.assign(new Error(err.detail ?? "Erro na API"), { status: res.status });
  }
  return res.json();
}

function filterSeed(list, { category, collection, waterproof, q, sort, page = 1, pageSize = 12 } = {}) {
  let result = list.filter((p) => p.stock > 0 || true); // mostra esgotados também

  if (category)   result = result.filter((p) => p.categories.includes(category));
  if (collection) result = result.filter((p) => p.collections.includes(collection));
  if (waterproof) result = result.filter((p) => p.isWaterproof);
  if (q) {
    const lq = q.toLowerCase();
    result = result.filter((p) => p.name.toLowerCase().includes(lq));
  }

  if (sort === "price_asc")  result = [...result].sort((a, b) => a.price - b.price);
  if (sort === "price_desc") result = [...result].sort((a, b) => b.price - a.price);
  if (sort === "newest")     result = [...result].sort((a, b) => (b.isNew ? 1 : 0) - (a.isNew ? 1 : 0));

  const total = result.length;
  const start = (page - 1) * pageSize;
  const items = result.slice(start, start + pageSize);

  return { items, total, page, pageSize, totalPages: Math.ceil(total / pageSize) };
}
