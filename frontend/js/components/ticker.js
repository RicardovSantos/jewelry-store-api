const MESSAGES = [
  "🌟 Seja bem-vinda à Demo Semijoias",
  "🚚 Enviamos para todo o Brasil — pedido em menos de 24h",
  "✨ Oportunidade única — peças por tempo limitado",
  "🎁 Cupons disponíveis — use PRIMEIRA10 e ganhe 10% off",
  "💍 Semijoias folheadas com qualidade garantida",
];

export function renderTicker(el) {
  // duplica os itens para criar loop seamless
  const allItems = [...MESSAGES, ...MESSAGES, ...MESSAGES];
  const html = allItems.map(m =>
    `<span class="ticker__item">${m}</span>`
  ).join('<span class="ticker__sep" aria-hidden="true">✦</span>');

  el.innerHTML = `
    <div class="ticker" role="marquee" aria-label="Avisos da loja">
      <div class="ticker__track">${html}</div>
    </div>`;
}
