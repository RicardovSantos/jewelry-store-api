export function renderFooter(el, root = "") {
  el.innerHTML = `
    <section class="newsletter">
      <div class="newsletter__inner container">
        <h2 class="newsletter__title">NEWSLETTER</h2>
        <p class="newsletter__sub">Receba novidades</p>
        <form class="newsletter__form" id="newsletter-form" novalidate>
          <input class="newsletter__input" type="email" name="email" placeholder="Cadastre seu e-mail..." aria-label="Seu e-mail" required>
          <button class="newsletter__btn" type="submit">Enviar</button>
        </form>
        <p class="newsletter__msg" id="nl-msg" hidden></p>
      </div>
    </section>

    <footer class="footer">
      <div class="footer__inner container">
        <div class="footer__col">
          <h3 class="footer__heading">INSTITUCIONAL</h3>
          <ul class="footer__links">
            <li><a href="${root}pages/privacidade.html">Política de privacidade</a></li>
            <li><a href="${root}pages/faq.html">Dúvidas frequentes</a></li>
            <li><a href="${root}pages/prazos-entregas.html">Prazos e entregas</a></li>
            <li><a href="${root}pages/trocas-devolucoes.html">Trocas e devoluções</a></li>
          </ul>
        </div>
        <div class="footer__col">
          <h3 class="footer__heading">INFORMAÇÕES</h3>
          <ul class="footer__links">
            <li><a href="${root}pages/sobre.html">Sobre nós</a></li>
            <li><a href="${root}pages/contato.html">Contato</a></li>
            <li><a href="${root}pages/meus-pedidos.html">Meus pedidos</a></li>
            <li><a href="${root}pages/cadastro.html">Cadastre-se</a></li>
          </ul>
        </div>
        <div class="footer__col">
          <h3 class="footer__heading">CONTATO</h3>
          <ul class="footer__links">
            <li><a href="tel:+5500000000000">(00) 00000-0000</a></li>
            <li><a href="mailto:contato@loja-demo.example">contato@loja-demo.example</a></li>
            <li><a href="mailto:suporte@loja-demo.example">suporte@loja-demo.example</a></li>
            <li><a href="mailto:financeiro@loja-demo.example">financeiro@loja-demo.example</a></li>
          </ul>
        </div>
        <div class="footer__col footer__col--social">
          <h3 class="footer__heading">REDES SOCIAIS</h3>
          <div class="footer__social">
            <a href="#" aria-label="Instagram" class="footer__social-link">
              <svg class="icon icon--lg"><use href="${root}assets/icons/icons.svg#icon-instagram"/></svg>
            </a>
            <a href="#" aria-label="Facebook" class="footer__social-link">
              <svg class="icon icon--lg"><use href="${root}assets/icons/icons.svg#icon-facebook"/></svg>
            </a>
            <a href="#" aria-label="TikTok" class="footer__social-link">
              <svg class="icon icon--lg"><use href="${root}assets/icons/icons.svg#icon-tiktok"/></svg>
            </a>
          </div>
        </div>
      </div>

      <div class="footer__payments container">
        <span>Meios de pagamento</span>
        <div class="footer__payment-icons">
          <img class="payment-icon" src="${root}assets/icons/payments/visa.svg" alt="Visa" loading="lazy" decoding="async">
          <img class="payment-icon" src="${root}assets/icons/payments/mastercard.svg" alt="Mastercard" loading="lazy" decoding="async">
          <img class="payment-icon" src="${root}assets/icons/payments/pix.svg" alt="Pix" loading="lazy" decoding="async">
          <img class="payment-icon" src="${root}assets/icons/payments/boleto.svg" alt="Boleto" loading="lazy" decoding="async">
          <img class="payment-icon" src="${root}assets/icons/payments/amex.svg" alt="American Express" loading="lazy" decoding="async">
        </div>
      </div>

      <div class="footer__bottom">
        <p>Copyright Demo Semijoias — ${new Date().getFullYear()}. Todos os direitos reservados.</p>
      </div>
    </footer>

    <a class="whatsapp-fab" href="https://wa.me/5500000000000" target="_blank" rel="noopener" aria-label="Falar no WhatsApp">
      <svg class="icon icon--lg"><use href="${root}assets/icons/icons.svg#icon-whatsapp"/></svg>
    </a>`;

  const form = el.querySelector("#newsletter-form");
  const nlMsg = el.querySelector("#nl-msg");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const email = form.email.value.trim();
    if (!email) return;
    try {
      const { subscribeNewsletter } = await import("../api.js");
      await subscribeNewsletter(email);
      nlMsg.style.color = "green";
      nlMsg.textContent = "Obrigado! Você está inscrito.";
    } catch (err) {
      nlMsg.style.color = err?.status === 409 ? "var(--c-texto-suave)" : "red";
      nlMsg.textContent = err?.status === 409 ? "E-mail já inscrito." : "Erro ao inscrever. Tente novamente.";
    }
    nlMsg.hidden = false;
    form.reset();
  });
}
