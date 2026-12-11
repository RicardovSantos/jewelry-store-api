import mercadopago
from sqlalchemy.orm import Session
from app.config import settings
from app.models.order import Order, Payment

sdk = mercadopago.SDK(settings.mp_access_token)


def create_payment(order: Order, method: str, db: Session) -> dict:
    if method == "pix":
        return _create_pix(order, db)
    return _create_card_preference(order, db)


def _create_pix(order: Order, db: Session) -> dict:
    payload = {
        "transaction_amount": float(order.total),
        "description": f"Pedido #{order.id} — Demo Semijoias",
        "payment_method_id": "pix",
        "payer": {"email": order.customer_email},
    }
    response = sdk.payment().create(payload)
    if response["status"] not in (200, 201):
        raise RuntimeError(f"Mercado Pago erro: {response['response'].get('message', 'desconhecido')}")

    data = response["response"]
    provider_id = str(data["id"])
    txn = data.get("point_of_interaction", {}).get("transaction_data", {})

    payment = Payment(
        order_id=order.id,
        provider="mercadopago",
        provider_payment_id=provider_id,
        method="pix",
        amount=float(order.total),
        status="pending",
        raw_payload=data,
    )
    db.add(payment)
    db.commit()

    return {
        "method": "pix",
        "provider_payment_id": provider_id,
        "qr_code": txn.get("qr_code", ""),
        "qr_code_base64": txn.get("qr_code_base64", ""),
        "copia_e_cola": txn.get("qr_code", ""),
    }


def _create_card_preference(order: Order, db: Session) -> dict:
    payload = {
        "items": [{"title": f"Pedido #{order.id} — Demo Semijoias",
                   "quantity": 1,
                   "unit_price": float(order.total)}],
        "payer": {"email": order.customer_email},
        "back_urls": {
            "success": f"{settings.frontend_url}/pages/pedido-confirmado.html?order={order.id}",
            "failure": f"{settings.frontend_url}/pages/checkout.html",
        },
        "auto_return": "approved",
        "external_reference": str(order.id),
    }
    response = sdk.preference().create(payload)
    if response["status"] not in (200, 201):
        raise RuntimeError(f"Mercado Pago erro: {response['response'].get('message', 'desconhecido')}")

    data = response["response"]
    provider_id = str(data["id"])

    payment = Payment(
        order_id=order.id,
        provider="mercadopago",
        provider_payment_id=provider_id,
        method="card",
        amount=float(order.total),
        status="pending",
        raw_payload=data,
    )
    db.add(payment)
    db.commit()

    return {
        "method": "card",
        "provider_payment_id": provider_id,
        "init_point": data.get("init_point", ""),
    }


def fetch_payment(provider_payment_id: str) -> dict | None:
    """Consulta o pagamento direto na API do Mercado Pago (fonte da verdade).

    O webhook só avisa que algo mudou; o status e o valor vêm daqui, nunca do corpo recebido.
    """
    response = sdk.payment().get(provider_payment_id)
    if response.get("status") != 200:
        return None
    return response["response"]
