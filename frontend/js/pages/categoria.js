import { getProducts, getCategories, getCollections } from "../api.js";
import { renderProductGrid } from "../components/product-card.js";

const ROOT = document.documentElement.dataset.root ?? "";
const qs   = new URLSearchParams(location.search);

let currentPage = 1;
const PAGE_SIZE  = 12;
let currentFilters = {};

async function init() {
  const [cats, colls] = await Promise.all([getCategories(), getCollections()]);

  const cat  = qs.get("cat");
  const coll = qs.get("colecao");
  const wt   = qs.get("waterproof");

  // título
  const titleEl = document.getElementById("listing-title");
  const breadEl = document.getElementById("breadcrumb");
  if (cat) {
    const c = cats.find((x) => x.slug === cat);
    titleEl.textContent = c?.name ?? cat;
    breadEl.innerHTML = `<a href="${ROOT}index.html">Início</a><span>${c?.name ?? cat}</span>`;
  } else if (coll) {
    const c = colls.find((x) => x.slug === coll);
    titleEl.textContent = c?.name ?? coll;
    breadEl.innerHTML = `<a href="${ROOT}index.html">Início</a><span>${c?.name ?? coll}</span>`;
  } else if (wt) {
    titleEl.textContent = "À Prova D'Água";
    breadEl.innerHTML = `<a href="${ROOT}index.html">Início</a><span>À Prova D'Água</span>`;
  } else {
    titleEl.textContent = "Todos os Produtos";
    breadEl.innerHTML = `<a href="${ROOT}index.html">Início</a><span>Produtos</span>`;
  }

  currentFilters = {
    category:   cat ?? undefined,
    collection: coll ?? undefined,
    waterproof: wt ? true : undefined,
  };

  // filtros de categoria (chips)
  const filtersEl = document.getElementById("filters");
  filtersEl.innerHTML = cats.map(({ slug, name }) =>
    `<button class="filter-chip${cat === slug ? " filter-chip--active" : ""}" data-cat="${slug}">${name}</button>`
  ).join("");

  filtersEl.querySelectorAll(".filter-chip").forEach((btn) => {
    btn.addEventListener("click", () => {
      const newCat = btn.classList.contains("filter-chip--active") ? undefined : btn.dataset.cat;
      currentFilters = { ...currentFilters, category: newCat };
      currentPage = 1;
      filtersEl.querySelectorAll(".filter-chip").forEach((b) => b.classList.toggle("filter-chip--active", b.dataset.cat === newCat));
      load();
    });
  });

  // ordenação
  const sortEl = document.getElementById("sort-select");
  sortEl.addEventListener("change", () => {
    currentFilters = { ...currentFilters, sort: sortEl.value || undefined };
    currentPage = 1;
    load();
  });

  load();
}

async function load() {
  const gridEl   = document.getElementById("product-grid");
  const countEl  = document.getElementById("listing-count");
  const paginEl  = document.getElementById("pagination");
  gridEl.innerHTML = `<div class="loading" style="grid-column:1/-1"></div>`;

  try {
    const data = await getProducts({ ...currentFilters, page: currentPage, pageSize: PAGE_SIZE });
    countEl.textContent = `${data.total} produto${data.total !== 1 ? "s" : ""}`;
    renderProductGrid(data.items, gridEl, ROOT);
    renderPagination(paginEl, data.totalPages);
  } catch {
    gridEl.innerHTML = `<p class="empty-state">Erro ao carregar produtos. Tente novamente.</p>`;
  }
}

function renderPagination(el, totalPages) {
  if (totalPages <= 1) { el.innerHTML = ""; return; }
  el.innerHTML = `
    <button class="pagination__btn" id="pg-prev" ${currentPage === 1 ? "disabled" : ""}>&#8249;</button>
    ${Array.from({ length: totalPages }, (_, i) => i + 1).map((p) =>
      `<button class="pagination__btn${p === currentPage ? " pagination__btn--active" : ""}" data-page="${p}">${p}</button>`
    ).join("")}
    <button class="pagination__btn" id="pg-next" ${currentPage === totalPages ? "disabled" : ""}>&#8250;</button>`;

  el.querySelector("#pg-prev")?.addEventListener("click", () => { currentPage--; load(); scrollTo(0, 0); });
  el.querySelector("#pg-next")?.addEventListener("click", () => { currentPage++; load(); scrollTo(0, 0); });
  el.querySelectorAll("[data-page]").forEach((btn) =>
    btn.addEventListener("click", () => { currentPage = +btn.dataset.page; load(); scrollTo(0, 0); })
  );
}

init();
