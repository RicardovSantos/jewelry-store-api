import { getProduct, getProducts } from "../api.js";
import { formatBRL, installmentLabel } from "../util/format.js";
import { add } from "../cart.js";
import { renderProductGrid } from "../components/product-card.js";

const ROOT = document.documentElement.dataset.root ?? "";
const slug = new URLSearchParams(location.search).get("slug");

async function init() {
  const contentEl = document.getElementById("product-content");
  if (!slug) { contentEl.innerHTML = `<p class="empty-state">Produto não encontrado.</p>`; return; }

  const product = await getProduct(slug);
  if (!product) { contentEl.innerHTML = `<p class="empty-state">Produto não encontrado. <a href="${ROOT}index.html">Voltar</a></p>`; return; }

  document.title = `${product.name} — Demo Semijoias`;

  const breadEl = document.getElementById("breadcrumb");
  breadEl.innerHTML = `<a href="${ROOT}index.html">Início</a><span>${product.categories?.[0] ?? "Produtos"}</span><span>${product.name}</span>`;

  const soldOut = product.stock === 0;
  const hasDiscount = product.compareAtPrice && product.compareAtPrice > product.price;

  contentEl.innerHTML = `
    <div class="product-gallery">
      <div class="product-gallery__main">
        <img id="main-img" src="${product.images?.[0] ?? ROOT + 'assets/img/produto-placeholder.svg'}" alt="${product.name}" width="500" height="500">
      </div>
      <div class="product-gallery__thumbs" id="thumbs"></div>
    </div>

    <div class="product-info">
      <h1 class="product-info__name">${product.name}</h1>
      <div class="product-info__price-row">
        ${hasDiscount ? `<span class="product-info__compare">${formatBRL(product.compareAtPrice)}</span>` : ""}
        <span class="product-info__price">${formatBRL(product.price)}</span>
      </div>
      <p class="product-info__install">${installmentLabel(product.price)}</p>
      ${product.isWaterproof ? `<p style="color:var(--c-azul);font-weight:600;font-size:var(--fs-300)">💧 À prova d'água — vai na piscina, mar e academia</p>` : ""}

      <div class="product-info__qty">
        <div class="qty-control">
          <button class="qty-control__btn" id="qty-dec" aria-label="Diminuir">−</button>
          <span class="qty-control__val" id="qty-val">1</span>
          <button class="qty-control__btn" id="qty-inc" aria-label="Aumentar">+</button>
        </div>
        <span style="font-size:var(--fs-300);color:var(--c-texto-suave)">${soldOut ? "Esgotado" : `${product.stock} disponíveis`}</span>
      </div>

      <button class="btn btn--dark" id="add-cart" ${soldOut ? "disabled" : ""} style="padding:var(--sp-3) var(--sp-8)">
        ${soldOut ? "Esgotado" : "Adicionar ao Carrinho"}
      </button>
      <a class="btn btn--outline" href="${ROOT}pages/carrinho.html" style="padding:var(--sp-3) var(--sp-8);text-align:center">Ver Carrinho</a>

      <div>
        <p style="font-weight:700;margin-bottom:var(--sp-2)">Descrição</p>
        <p class="product-info__desc">${product.description}</p>
      </div>
    </div>`;

  // galeria de thumbs
  const thumbsEl = document.getElementById("thumbs");
  const mainImg  = document.getElementById("main-img");
  (product.images ?? [ROOT + "assets/img/produto-placeholder.svg"]).forEach((src, i) => {
    const btn = document.createElement("button");
    btn.className = `product-gallery__thumb${i === 0 ? " product-gallery__thumb--active" : ""}`;
    btn.innerHTML = `<img src="${src}" alt="Imagem ${i + 1}">`;
    btn.addEventListener("click", () => {
      mainImg.src = src;
      thumbsEl.querySelectorAll(".product-gallery__thumb").forEach((t) => t.classList.remove("product-gallery__thumb--active"));
      btn.classList.add("product-gallery__thumb--active");
    });
    thumbsEl.appendChild(btn);
  });

  // quantidade
  let qty = 1;
  const qtyEl = document.getElementById("qty-val");
  document.getElementById("qty-dec").addEventListener("click", () => { if (qty > 1) { qty--; qtyEl.textContent = qty; } });
  document.getElementById("qty-inc").addEventListener("click", () => { qty++; qtyEl.textContent = qty; });

  // add ao carrinho
  if (!soldOut) {
    document.getElementById("add-cart").addEventListener("click", () => {
      add(product, qty);
      const btn = document.getElementById("add-cart");
      btn.textContent = "Adicionado ✓";
      setTimeout(() => { btn.textContent = "Adicionar ao Carrinho"; }, 1500);
    });
  }

  // produtos relacionados
  const relSect = document.getElementById("related-section");
  const relGrid = document.getElementById("related-grid");
  const { items } = await getProducts({ category: product.categories?.[0], pageSize: 4 });
  const related = items.filter((p) => p.slug !== slug).slice(0, 4);
  if (related.length) { relSect.hidden = false; renderProductGrid(related, relGrid, ROOT); }
}

init();
