import hashlib
import hmac
import time

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel, Field

from app.config import settings
from app.core.order_access import order_with_access
from app.database import get_db
from app.models.order import Order, OrderItem, Payment
from app.models.product import Product
from app.services import payment_mercadopago
from app.services.payment_mercadopago import create_payment

router = APIRouter(prefix="/api", tags=["payments"])

WEBHOOK_TOLERANCIA_S = 600


class PaymentInitIn(BaseModel):
    method: str = Field(pattern="^(pix|card)$")


@router.post("/orders/{order_id}/pay")
def initiate_payment(body: PaymentInitIn, order: Order = Depends(order_with_access), db: Session = Depends(get_db)):
    if order.status not in ("pending",):
        raise HTTPException(status_code=409, detail="Pedido já processado")
    try:
        return create_payment(order, body.method, db)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))


_STATUS_MAP = {
    "approved": "paid",
    "cancelled": "cancelled",
    "rejected": "cancelled",
    "refunded": "refunded",
}


def _assinatura_valida(secret: str, x_signature: str | None, x_request_id: str | None, data_id: str) -> bool:
    """Valida o cabeçalho x-signature do Mercado Pago (HMAC-SHA256 do manifest)."""
    if not secret or not x_signature:
        return False
    partes = dict(p.split("=", 1) for p in x_signature.split(",") if "=" in p)
    ts, v1 = partes.get("ts"), partes.get("v1")
    if not ts or not v1:
        return False
    try:
        if abs(time.time() - int(ts) / (1000 if int(ts) > 10**11 else 1)) > WEBHOOK_TOLERANCIA_S:
            return False
    except ValueError:
        return False
    manifest = f"id:{data_id.lower()};request-id:{x_request_id or ''};ts:{ts};"
    esperado = hmac.new(secret.encode(), manifest.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(esperado, v1)


@router.post("/payments/mercadopago/webhook")
async def mercadopago_webhook(
    request: Request,
    db: Session = Depends(get_db),
    x_signature: str | None = Header(default=None),
    x_request_id: str | None = Header(default=None),
):
    if not settings.mp_webhook_secret:
        # Sem segredo configurado não há como autenticar o chamador: recusa (fail closed).
        raise HTTPException(status_code=503, detail="Webhook não configurado")

    try:
        payload = await request.json()
    except ValueError:
        raise HTTPException(status_code=400, detail="Corpo inválido")
    if not isinstance(payload, dict):
        raise HTTPException(status_code=400, detail="Corpo inválido")

    data = payload.get("data")
    provider_payment_id = str(data.get("id", "")) if isinstance(data, dict) else ""

    if not _assinatura_valida(settings.mp_webhook_secret, x_signature, x_request_id, provider_payment_id):
        raise HTTPException(status_code=401, detail="Assinatura inválida")

    if payload.get("type") != "payment" or not provider_payment_id:
        return {"ok": True}

    # O corpo do webhook não é confiável: consulta o status real no Mercado Pago.
    remote = payment_mercadopago.fetch_payment(provider_payment_id)
    if not remote:
        raise HTTPException(status_code=502, detail="Não foi possível confirmar o pagamento")

    payment = db.scalar(select(Payment).where(Payment.provider_payment_id == provider_payment_id))
    if not payment and remote.get("external_reference"):
        ref = str(remote["external_reference"])
        if ref.isdigit():
            payment = db.scalar(
                select(Payment).where(Payment.order_id == int(ref), Payment.provider == "mercadopago")
                .order_by(Payment.id.desc())
            )
    if not payment:
        return {"ok": True}

    incoming_status = str(remote.get("status", ""))
    order_status = _STATUS_MAP.get(incoming_status)
    if not order_status:
        return {"ok": True}

    order = db.scalar(select(Order).where(Order.id == payment.order_id))
    if not order:
        return {"ok": True}

    # Valor pago tem de bater com o do pedido, senão não marca como pago.
    if incoming_status == "approved":
        valor = remote.get("transaction_amount")
        if valor is None or round(float(valor), 2) != round(float(order.total), 2):
            raise HTTPException(status_code=422, detail="Valor do pagamento diverge do pedido")

    if incoming_status == "approved" and payment.status != "approved":
        payment.status = "approved"
        order.status = "paid"
        _decrement_stock(order, db)
    elif incoming_status != "approved" and payment.status != incoming_status:
        # Não rebaixa um pedido já pago, exceto estorno.
        if order.status != "paid" or incoming_status == "refunded":
            payment.status = incoming_status
            order.status = order_status

    db.commit()
    return {"ok": True}


def _decrement_stock(order: Order, db: Session) -> None:
    for item in db.scalars(select(OrderItem).where(OrderItem.order_id == order.id)).all():
        if item.product_id:
            product = db.scalar(select(Product).where(Product.id == item.product_id))
            if product:
                product.stock = max(0, product.stock - item.quantity)
