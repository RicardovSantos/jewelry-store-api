import { formatBRL, installmentLabel } from "../util/format.js";
import { add } from "../cart.js";

export function renderProductCard(product, root = "") {
  const soldOut  = product.stock === 0;
  const hasDiscount = product.compareAtPrice && product.compareAtPrice > product.price;

  const card = document.createElement("article");
  card.className = "product-card";
  card.innerHTML = `
    <a class="product-card__img-link" href="${root}pages/produto.html?slug=${product.slug}" tabindex="-1">
      <div class="product-card__img-wrap">
        ${soldOut ? '<span class="product-card__badge product-card__badge--esgotado">Esgotado</span>' : ""}
        ${product.isNew && !soldOut ? '<span class="product-card__badge product-card__badge--novo">Novo</span>' : ""}
        ${product.isWaterproof ? '<span class="product-card__badge product-card__badge--water">💧 À prova d\'água</span>' : ""}
        <img src="${product.images?.[0] ?? root + 'assets/img/produto-placeholder.svg'}"
          alt="${product.name}" loading="lazy" width="300" height="300">
      </div>
    </a>
    <div class="product-card__info">
      <a class="product-card__name" href="${root}pages/produto.html?slug=${product.slug}">${product.name}</a>
      <div class="product-card__pricing">
        ${hasDiscount ? `<span class="product-card__compare">${formatBRL(product.compareAtPrice)}</span>` : ""}
        <span class="product-card__price">${formatBRL(product.price)}</span>
      </div>
      <p class="product-card__install">${installmentLabel(product.price)}</p>
      <button class="product-card__btn btn btn--dark" ${soldOut ? "disabled" : ""} data-slug="${product.slug}">
        ${soldOut ? "Esgotado" : "Comprar"}
      </button>
    </div>`;

  if (!soldOut) {
    card.querySelector(".product-card__btn").addEventListener("click", (e) => {
      e.preventDefault();
      add(product);
      const btn = e.currentTarget;
      btn.textContent = "Adicionado ✓";
      btn.classList.add("btn--added");
      setTimeout(() => { btn.textContent = "Comprar"; btn.classList.remove("btn--added"); }, 1500);
    });
  }
  return card;
}

export function renderProductGrid(products, container, root = "") {
  container.innerHTML = "";
  if (!products.length) {
    container.innerHTML = `<p class="empty-state">Nenhum produto encontrado.</p>`;
    return;
  }
  products.forEach((p) => container.appendChild(renderProductCard(p, root)));
}
