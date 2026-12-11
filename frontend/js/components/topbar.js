const MESSAGES = [
  "FRETE GRÁTIS NAS COMPRAS ACIMA DE R$199",
  "GANHE 10% NA 1ª COMPRA — CUPOM: PRIMEIRA10",
  "PARCELAMENTO EM ATÉ 6X SEM JUROS NO CARTÃO",
];

export function renderTopbar(el) {
  let idx = 0;
  el.innerHTML = `
    <div class="topbar">
      <button class="topbar__arrow" id="tb-prev" aria-label="Anterior">&#8249;</button>
      <p class="topbar__msg" id="tb-msg">${MESSAGES[0]}</p>
      <button class="topbar__arrow" id="tb-next" aria-label="Próximo">&#8250;</button>
    </div>`;

  const msg = el.querySelector("#tb-msg");
  const show = (i) => {
    idx = (i + MESSAGES.length) % MESSAGES.length;
    msg.style.opacity = 0;
    setTimeout(() => { msg.textContent = MESSAGES[idx]; msg.style.opacity = 1; }, 180);
  };

  el.querySelector("#tb-prev").addEventListener("click", () => show(idx - 1));
  el.querySelector("#tb-next").addEventListener("click", () => show(idx + 1));

  setInterval(() => show(idx + 1), 4000);
}
