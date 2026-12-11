import { renderTopbar } from "./components/topbar.js?v=2";
import { renderHeader  } from "./components/header.js?v=3";
import { renderNav     } from "./components/nav.js?v=2";
import { renderFooter  } from "./components/footer.js?v=2";
import { renderTicker  } from "./components/ticker.js?v=2";

const ROOT = document.documentElement.dataset.root ?? "";

// Injeta o sprite de ícones SVG no topo do body
fetch(`${ROOT}assets/icons/icons.svg`)
  .then((r) => r.text())
  .then((svg) => {
    const div = document.createElement("div");
    div.style.cssText = "position:absolute;width:0;height:0;overflow:hidden;";
    div.innerHTML = svg;
    document.body.prepend(div);
  });

const topbarEl = document.getElementById("topbar");
const headerEl = document.getElementById("header");
const navEl    = document.getElementById("nav");
const tickerEl = document.getElementById("ticker");
const footerEl = document.getElementById("footer");

if (topbarEl) renderTopbar(topbarEl);
if (headerEl) renderHeader(headerEl, ROOT);
if (navEl)    renderNav(navEl, ROOT);
if (tickerEl) renderTicker(tickerEl);
if (footerEl) renderFooter(footerEl, ROOT);

// ── Hamburger drawer (mobile) ─────────────────────────────────────────────
const hamburgerBtn = document.getElementById("nav-toggle");
if (hamburgerBtn) {
  hamburgerBtn.addEventListener("click", (e) => {
    e.stopPropagation();
    const nav = document.querySelector("#nav .nav");
    if (!nav) return;
    const open = nav.classList.toggle("nav--open");
    hamburgerBtn.setAttribute("aria-expanded", String(open));
    document.body.style.overflow = open ? "hidden" : "";
  });

  document.addEventListener("click", (e) => {
    const nav = document.querySelector("#nav .nav");
    if (!nav?.classList.contains("nav--open")) return;
    if (e.target === hamburgerBtn || hamburgerBtn.contains(e.target)) return;
    if (e.target.closest(".nav__link") || !nav.contains(e.target)) {
      nav.classList.remove("nav--open");
      hamburgerBtn.setAttribute("aria-expanded", "false");
      document.body.style.overflow = "";
    }
  });
}
