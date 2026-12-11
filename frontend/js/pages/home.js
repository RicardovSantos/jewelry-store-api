import { getCategories, getProducts } from "../api.js";
import { renderProductGrid } from "../components/product-card.js";

const ROOT = document.documentElement.dataset.root ?? "";

async function init() {
  initHeroCarousel();
  await Promise.all([loadCategories(), loadSection("lancamentos", "grid-lancamentos"), loadSection("mais-vendidos", "grid-mais-vendidos"), loadSection("desapego", "grid-desapego")]);
}

// ── Carrossel automático do hero ───────────────────────────────────────────
function initHeroCarousel() {
  const carousel = document.getElementById("hero-carousel");
  if (!carousel) return;
  const slides = Array.from(carousel.querySelectorAll(".hero__slide"));
  const dotsEl = document.getElementById("hero-dots");
  if (slides.length <= 1) return;

  let index = 0;

  // cria os dots
  slides.forEach((_, i) => {
    const dot = document.createElement("button");
    dot.className = "hero__dot" + (i === 0 ? " hero__dot--active" : "");
    dot.setAttribute("aria-label", `Banner ${i + 1}`);
    dot.addEventListener("click", () => go(i, true));
    dotsEl?.appendChild(dot);
  });
  const dots = dotsEl ? Array.from(dotsEl.children) : [];

  function go(n, manual = false) {
    slides[index].classList.remove("hero__slide--active");
    dots[index]?.classList.remove("hero__dot--active");
    index = (n + slides.length) % slides.length;
    slides[index].classList.add("hero__slide--active");
    dots[index]?.classList.add("hero__dot--active");
    if (manual) restart();
  }

  let timer = setInterval(() => go(index + 1), 5000);
  function restart() {
    clearInterval(timer);
    timer = setInterval(() => go(index + 1), 5000);
  }

  // pausa ao tocar/passar o mouse
  carousel.addEventListener("mouseenter", () => clearInterval(timer));
  carousel.addEventListener("mouseleave", restart);
}

async function loadCategories() {
  const cats = await getCategories();
  const track = document.getElementById("cat-track");
  if (!track) return;

  track.innerHTML = cats.map(({ slug, name, image_url, image }) => `
    <a class="cat-item" href="${ROOT}pages/categoria.html?cat=${slug}">
      <img class="cat-item__img"
        src="${image_url || image || ROOT + 'assets/img/cat-placeholder.svg'}"
        alt="${name}" loading="lazy" width="130" height="130"
        onerror="this.style.display='none'">
      <span class="cat-item__label">${name}</span>
    </a>`).join("");

  // ── Navegação do carrossel ──────────────────────────────────────────────
  const prevBtn  = document.getElementById("cat-prev");
  const nextBtn  = document.getElementById("cat-next");
  const viewport = track.parentElement;

  if (!prevBtn || !nextBtn) return;

  let index = 0;
  const visible = () => window.innerWidth >= 640 ? 6 : 4;
  const total   = cats.length;

  function update() {
    const itemW = viewport.offsetWidth / visible();
    track.style.transform = `translateX(-${index * itemW}px)`;
    prevBtn.disabled = index === 0;
    nextBtn.disabled = index >= total - visible();
  }

  prevBtn.addEventListener("click", () => { if (index > 0) { index--; update(); } });
  nextBtn.addEventListener("click", () => { if (index < total - visible()) { index++; update(); } });
  window.addEventListener("resize", () => { index = Math.min(index, Math.max(0, total - visible())); update(); });

  update();
}

async function loadSection(collection, gridId) {
  const gridEl = document.getElementById(gridId);
  if (!gridEl) return;
  gridEl.innerHTML = `<div class="loading" style="grid-column:1/-1"></div>`;
  try {
    const { items } = await getProducts({ collection, pageSize: 4 });
    renderProductGrid(items, gridEl, ROOT);
  } catch {
    gridEl.innerHTML = `<p class="empty-state">Erro ao carregar produtos.</p>`;
  }
}

init();
