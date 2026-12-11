import { count } from "../cart.js";
import { isLoggedIn } from "../auth.js";

const ROOT = document.documentElement.dataset.root ?? "";

export function renderHeader(el) {
  el.innerHTML = `
    <header class="header">

      <!-- ── Linha principal ───────────────────────────────────────────── -->
      <div class="header__inner container">

        <!-- Esquerda: hamburger (mobile) | busca (desktop) -->
        <div class="header__left">
          <!-- Hamburger — só mobile -->
          <button class="header__hamburger" id="nav-toggle" aria-label="Abrir menu" aria-expanded="false">
            <span class="header__hamburger-line"></span>
            <span class="header__hamburger-line"></span>
            <span class="header__hamburger-line"></span>
          </button>
          <!-- Busca inline — só desktop -->
          <form class="header__search-form header__search-form--desktop" action="${ROOT}pages/busca.html" method="GET">
            <input class="header__search-input" type="search" name="q"
              placeholder="Buscar..." autocomplete="off" aria-label="Buscar produtos">
            <button class="header__search-submit" type="submit" aria-label="Buscar">
              <svg class="icon"><use href="${ROOT}assets/icons/icons.svg#icon-search"/></svg>
            </button>
          </form>
        </div>

        <!-- Centro: logo -->
        <a class="header__logo" href="${ROOT}index.html" aria-label="Demo Semijoias — Início">
          <span class="header__logo-text">Demo Semijoias</span>
        </a>

        <!-- Direita: conta (desktop) + carrinho -->
        <div class="header__right">
          <a class="header__icon-btn header__account-btn" href="${ROOT}pages/${isLoggedIn() ? 'minha-conta' : 'login'}.html" aria-label="Minha conta" id="account-link">
            <svg class="icon"><use href="${ROOT}assets/icons/icons.svg#icon-user"/></svg>
          </a>
          <a class="header__icon-btn header__cart-btn" href="${ROOT}pages/carrinho.html" aria-label="Carrinho">
            <svg class="icon"><use href="${ROOT}assets/icons/icons.svg#icon-cart"/></svg>
            <span class="header__badge" id="cart-badge" ${count() === 0 ? 'hidden' : ''}>${count()}</span>
          </a>
        </div>
      </div>

      <!-- ── Busca mobile — sempre visível abaixo do header ───────────── -->
      <div class="header__search-mobile">
        <form class="header__search-form--mobile container" action="${ROOT}pages/busca.html" method="GET">
          <input class="header__search-input--mobile" type="search" name="q"
            placeholder="Buscar..." autocomplete="off" aria-label="Buscar produtos">
          <button type="submit" aria-label="Buscar">
            <svg class="icon"><use href="${ROOT}assets/icons/icons.svg#icon-search"/></svg>
          </button>
        </form>
      </div>

    </header>`;

  // Hamburger handler — instalado em main.js para evitar cache de módulo

  const badge       = el.querySelector("#cart-badge");
  const accountLink = el.querySelector("#account-link");

  window.addEventListener("cart:changed", (e) => {
    badge.textContent = e.detail.count;
    badge.hidden = e.detail.count === 0;
  });

  window.addEventListener("auth:changed", () => {
    accountLink.href = `${ROOT}pages/${isLoggedIn() ? "minha-conta" : "login"}.html`;
  });
}
