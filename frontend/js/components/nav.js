const NAV_ITEMS = [
  { label: "Copa 26",           href: "categoria.html?colecao=copa-26",        highlight: true },
  { label: "Lançamentos",       href: "categoria.html?colecao=lancamentos" },
  { label: "Desapego Favoritas",href: "categoria.html?colecao=desapego" },
  { label: "Mais Vendidos",     href: "categoria.html?colecao=mais-vendidos" },
  { label: "À Prova D'Água",   href: "categoria.html?waterproof=1" },
  { label: "Colares",           href: "categoria.html?cat=colares" },
  { label: "Brincos",           href: "categoria.html?cat=brincos" },
  { label: "Pulseiras",         href: "categoria.html?cat=pulseiras" },
  { label: "Anéis",             href: "categoria.html?cat=aneis" },
  { label: "Óculos e Relógios", href: "categoria.html?cat=oculos" },
];

export function renderNav(el, root = "") {
  const items = NAV_ITEMS.map(({ label, href, highlight }) =>
    `<li><a class="nav__link${highlight ? " nav__link--highlight" : ""}" href="${root}pages/${href}">${label}</a></li>`
  ).join("");

  el.innerHTML = `
    <nav class="nav" aria-label="Categorias">
      <button class="nav__arrow nav__arrow--left" id="nav-left" aria-label="Rolar esquerda">
        <svg class="icon"><use href="${root}assets/icons/icons.svg#icon-chevron-left"/></svg>
      </button>
      <ul class="nav__list" id="nav-list" role="list">${items}</ul>
      <button class="nav__arrow nav__arrow--right" id="nav-right" aria-label="Rolar direita">
        <svg class="icon"><use href="${root}assets/icons/icons.svg#icon-chevron-right"/></svg>
      </button>
    </nav>`;

  const list = el.querySelector("#nav-list");
  el.querySelector("#nav-left").addEventListener("click",  () => list.scrollBy({ left: -200, behavior: "smooth" }));
  el.querySelector("#nav-right").addEventListener("click", () => list.scrollBy({ left:  200, behavior: "smooth" }));

  // marca link ativo
  const path = location.pathname + location.search;
  el.querySelectorAll(".nav__link").forEach((a) => {
    if (path.includes(a.getAttribute("href").split("?")[0])) a.classList.add("nav__link--active");
  });
}
