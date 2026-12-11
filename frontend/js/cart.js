const KEY = "demo_cart";

function load() {
  try { return JSON.parse(localStorage.getItem(KEY)) || []; }
  catch { return []; }
}

function save(items) {
  localStorage.setItem(KEY, JSON.stringify(items));
  window.dispatchEvent(new CustomEvent("cart:changed", { detail: { count: count() } }));
}

export function items() { return load(); }

export function count() { return load().reduce((n, i) => n + i.qty, 0); }

export function subtotal() { return load().reduce((n, i) => n + i.price * i.qty, 0); }

export function add(product, qty = 1) {
  const cart = load();
  const existing = cart.find((i) => i.slug === product.slug);
  if (existing) {
    existing.qty += qty;
  } else {
    cart.push({ slug: product.slug, name: product.name, price: product.price,
      image: product.images?.[0] ?? "", qty });
  }
  save(cart);
}

export function remove(slug) {
  save(load().filter((i) => i.slug !== slug));
}

export function setQty(slug, qty) {
  if (qty < 1) { remove(slug); return; }
  const cart = load();
  const item = cart.find((i) => i.slug === slug);
  if (item) { item.qty = qty; save(cart); }
}

export function clear() { save([]); }
