import { getProducts } from "../api.js";
import { renderProductGrid } from "../components/product-card.js";

const ROOT = document.documentElement.dataset.root ?? "";
const q    = new URLSearchParams(location.search).get("q") ?? "";

async function init() {
  const titleEl = document.getElementById("search-title");
  const gridEl  = document.getElementById("search-grid");

  titleEl.innerHTML = q
    ? `Resultados para <strong>"${q}"</strong>`
    : "Digite algo para buscar";

  if (!q) { gridEl.innerHTML = ""; return; }

  try {
    const { items, total } = await getProducts({ q });
    titleEl.innerHTML = `<strong>${total}</strong> resultado${total !== 1 ? "s" : ""} para <strong>"${q}"</strong>`;
    renderProductGrid(items, gridEl, ROOT);
  } catch {
    gridEl.innerHTML = `<p class="empty-state">Erro na busca. Tente novamente.</p>`;
  }
}

init();
