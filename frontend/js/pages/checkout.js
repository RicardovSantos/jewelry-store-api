import { items, subtotal, clear } from "../cart.js";
import { formatBRL } from "../util/format.js";
import { createOrder, initiatePayment, validateCoupon } from "../api.js";

const ROOT = document.documentElement.dataset.root ?? "";

// ── Resumo do pedido ──────────────────────────────────────────────────────────

let appliedCoupon = null;

function renderSummary() {
  const cartItems = items();
  const el  = document.getElementById("checkout-items");
  const tot = document.getElementById("checkout-total");
  const dis = document.getElementById("checkout-discount");

  el.innerHTML = cartItems.map(({ name, price, qty }) =>
    `<div class="cart-summary__row"><span>${name} (${qty}x)</span><span>${formatBRL(price * qty)}</span></div>`
  ).join("") || `<p style="font-size:var(--fs-300);color:var(--c-texto-suave)">Carrinho vazio</p>`;

  const base = subtotal();
  const discount = appliedCoupon ? appliedCoupon.discount : 0;
  if (dis) {
    dis.style.display = discount > 0 ? "" : "none";
    if (discount > 0) dis.textContent = `− ${formatBRL(discount)}`;
  }
  tot.textContent = formatBRL(base - discount);
}

// ── Cupom ─────────────────────────────────────────────────────────────────────

const couponBtn = document.getElementById("apply-coupon");
if (couponBtn) {
  couponBtn.addEventListener("click", async () => {
    const input  = document.getElementById("coupon-code");
    const msgEl  = document.getElementById("coupon-msg");
    const code   = input?.value?.trim();
    if (!code) return;
    msgEl.textContent = "";
    try {
      const result = await validateCoupon(code, subtotal());
      appliedCoupon = result;
      msgEl.style.color = "green";
      msgEl.textContent = `Cupom aplicado: ${formatBRL(result.discount)} de desconto`;
      renderSummary();
    } catch (err) {
      appliedCoupon = null;
      msgEl.style.color = "red";
      msgEl.textContent = err.status === 404 ? "Cupom não encontrado." : (err.message ?? "Cupom inválido.");
      renderSummary();
    }
  });
}

// ── Validação de formulário ───────────────────────────────────────────────────

function validate(form) {
  let ok = true;
  form.querySelectorAll("[required]").forEach((input) => {
    input.classList.remove("error");
    if (!input.value.trim()) { input.classList.add("error"); ok = false; }
  });
  return ok;
}

// ── PIX overlay ───────────────────────────────────────────────────────────────

function showPixOverlay(paymentData) {
  const overlay = document.getElementById("pix-overlay");
  if (!overlay) return;
  const qrImg  = document.getElementById("pix-qr-img");
  const copiaEl = document.getElementById("pix-copia-cola");

  if (qrImg && paymentData.qr_code_base64) {
    qrImg.src = `data:image/png;base64,${paymentData.qr_code_base64}`;
    qrImg.hidden = false;
  }
  if (copiaEl) copiaEl.value = paymentData.copia_e_cola ?? paymentData.qr_code ?? "";
  overlay.style.display = "flex";

  const copyBtn = document.getElementById("pix-copy-btn");
  if (copyBtn && copiaEl) {
    copyBtn.addEventListener("click", () => {
      navigator.clipboard?.writeText(copiaEl.value);
      copyBtn.textContent = "Copiado!";
      setTimeout(() => { copyBtn.textContent = "Copiar código"; }, 2000);
    });
  }
}

// ── Submit ────────────────────────────────────────────────────────────────────

document.getElementById("checkout-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const form = e.target;
  if (!validate(form)) { form.querySelector(".error")?.focus(); return; }

  const btn = document.getElementById("checkout-submit");
  btn.disabled = true;
  btn.textContent = "Processando...";

  const fd = new FormData(form);
  const method = fd.get("payment");
  const cartItems = items();

  const payload = {
    name: fd.get("nome"),
    email: fd.get("email"),
    cpf: fd.get("cpf") ?? "",
    phone: fd.get("telefone") ?? "",
    cep: fd.get("cep"),
    street: fd.get("rua"),
    number: fd.get("numero"),
    complement: fd.get("complemento") ?? "",
    neighborhood: fd.get("bairro"),
    city: fd.get("cidade"),
    state: fd.get("estado"),
    items: cartItems.map(({ slug, qty }) => ({ slug, qty })),
    coupon_code: appliedCoupon ? appliedCoupon.code : null,
  };

  try {
    const order = await createOrder(payload);
    clear();

    // Iniciar pagamento
    const mpMethod = method === "pix" ? "pix" : "card";
    try {
      const paymentData = await initiatePayment(order.id, mpMethod);

      if (mpMethod === "pix") {
        showPixOverlay(paymentData);
        btn.textContent = "Aguardando pagamento…";
        // Polling de status do pedido a cada 5s
        const poll = setInterval(async () => {
          try {
            const { getOrder } = await import("../api.js");
            const updated = await getOrder(order.id);
            if (updated.status === "paid") {
              clearInterval(poll);
              location.href = `pedido-confirmado.html?id=${order.id}`;
            }
          } catch { /* ignora */ }
        }, 5000);
      } else {
        // Cartão: redireciona para o checkout do Mercado Pago
        location.href = paymentData.init_point;
      }
    } catch {
      // Pagamento falhou (MP não configurado em dev) — redireciona para confirmado mock
      location.href = `pedido-confirmado.html?id=${order.id}&mock=1`;
    }
  } catch (err) {
    btn.disabled = false;
    btn.textContent = "Confirmar Pedido";
    const msg = err.status === 409 ? "Produto sem estoque. Atualize seu carrinho."
              : "Erro ao processar pedido. Tente novamente.";
    alert(msg);
  }
});

renderSummary();
