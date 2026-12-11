import { items, remove, setQty, subtotal, count } from "../cart.js";
import { formatBRL } from "../util/format.js";

const ROOT = document.documentElement.dataset.root ?? "";

function render() {
  const cartItems  = items();
  const itemsEl    = document.getElementById("cart-items");
  const summaryEl  = document.getElementById("cart-summary");
  const subtotalEl = document.getElementById("summary-subtotal");
  const totalEl    = document.getElementById("summary-total");

  if (!cartItems.length) {
    itemsEl.innerHTML = `
      <div style="text-align:center;padding:var(--sp-12) 0;">
        <p style="font-size:var(--fs-500);margin-bottom:var(--sp-4)">Seu carrinho está vazio</p>
        <a class="btn btn--dark" href="${ROOT}index.html">Continuar Comprando</a>
      </div>`;
    summaryEl.hidden = true;
    return;
  }

  summaryEl.hidden = false;
  itemsEl.innerHTML = cartItems.map(({ slug, name, price, image, qty }) => `
    <div class="cart-item" data-slug="${slug}">
      <img class="cart-item__img" src="${image || ROOT + 'assets/img/produto-placeholder.svg'}" alt="${name}">
      <div>
        <p class="cart-item__name">${name}</p>
        <p class="cart-item__price">${formatBRL(price)}</p>
        <div class="qty-control" style="margin-top:var(--sp-2)">
          <button class="qty-control__btn" data-action="dec" data-slug="${slug}">−</button>
          <span class="qty-control__val">${qty}</span>
          <button class="qty-control__btn" data-action="inc" data-slug="${slug}">+</button>
        </div>
      </div>
      <button class="cart-item__remove" data-slug="${slug}" aria-label="Remover">
        <svg style="width:1rem;height:1rem"><use href="${ROOT}assets/icons/icons.svg#icon-trash"/></svg>
      </button>
    </div>`).join("");

  subtotalEl.textContent = formatBRL(subtotal());
  totalEl.textContent    = formatBRL(subtotal());

  // eventos
  itemsEl.querySelectorAll("[data-action]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const s = btn.dataset.slug;
      const cur = items().find((i) => i.slug === s)?.qty ?? 1;
      setQty(s, btn.dataset.action === "inc" ? cur + 1 : cur - 1);
      render();
    });
  });
  itemsEl.querySelectorAll(".cart-item__remove").forEach((btn) => {
    btn.addEventListener("click", () => { remove(btn.dataset.slug); render(); });
  });
}

render();
window.addEventListener("cart:changed", render);
