import hashlib
import hmac
import time

import pytest
from app.models.order import Order, OrderItem, Payment
from app.models.product import Product


def _create_order_with_payment(db, product_slug, qty, stock):
    from app.models.product import Product
    from sqlalchemy import select

    product = db.scalar(select(Product).where(Product.slug == product_slug))
    order = Order(
        customer_name="Test",
        customer_email="test@ex.com",
        subtotal=float(product.price) * qty,
        total=float(product.price) * qty,
        discount_total=0,
        shipping_cost=0,
        status="pending",
    )
    db.add(order)
    db.flush()

    db.add(OrderItem(
        order_id=order.id,
        product_id=product.id,
        product_name=product.name,
        unit_price=float(product.price),
        quantity=qty,
        line_total=float(product.price) * qty,
    ))

    payment = Payment(
        order_id=order.id,
        provider="mercadopago",
        provider_payment_id="PAY-TEST-001",
        method="pix",
        amount=float(product.price) * qty,
        status="pending",
    )
    db.add(payment)
    db.commit()
    return order, payment, product


SECRET = "segredo-de-webhook-de-teste"


def _headers(data_id, secret=SECRET, ts=None, request_id="req-1"):
    ts = str(ts if ts is not None else int(time.time()))
    manifest = f"id:{str(data_id).lower()};request-id:{request_id};ts:{ts};"
    v1 = hmac.new(secret.encode(), manifest.encode(), hashlib.sha256).hexdigest()
    return {"x-signature": f"ts={ts},v1={v1}", "x-request-id": request_id}


def _post(client, status="approved", pay_id="PAY-TEST-001", amount=None, body_status=None, headers=None, monkeypatch=None, total=None):
    """Envia o webhook; o status/valor REAIS vêm do Mercado Pago (fetch_payment mockado)."""
    from app.services import payment_mercadopago
    remote = {"id": pay_id, "status": status, "transaction_amount": amount}
    payment_mercadopago.fetch_payment = lambda _id: remote
    body = {"type": "payment", "data": {"id": pay_id}, "action": "payment.updated"}
    if body_status:
        body["status"] = body_status
    return client.post("/api/payments/mercadopago/webhook", json=body,
                       headers=headers if headers is not None else _headers(pay_id))


# ── Aprovação ─────────────────────────────────────────────────────────────────

def test_webhook_approved_updates_order_and_payment(client, seed_db):
    from tests.conftest import SessionTest
    from sqlalchemy import select
    db = SessionTest()
    product = seed_db["products"][0]
    order, payment, _ = _create_order_with_payment(db, product.slug, 2, product.stock)
    initial_stock, total = product.stock, float(order.total)
    db.close()

    r = _post(client, "approved", amount=total)
    assert r.status_code == 200

    db2 = SessionTest()
    assert db2.scalar(select(Order).where(Order.id == order.id)).status == "paid"
    assert db2.scalar(select(Payment).where(Payment.id == payment.id)).status == "approved"
    assert db2.scalar(select(Product).where(Product.slug == product.slug)).stock == initial_stock - 2
    db2.close()


def test_webhook_idempotent_double_call(client, seed_db):
    from tests.conftest import SessionTest
    from sqlalchemy import select
    db = SessionTest()
    product = seed_db["products"][0]
    order, _, _ = _create_order_with_payment(db, product.slug, 1, product.stock)
    initial_stock, total = product.stock, float(order.total)
    db.close()

    _post(client, "approved", amount=total)
    _post(client, "approved", amount=total)

    db2 = SessionTest()
    assert db2.scalar(select(Product).where(Product.slug == product.slug)).stock == initial_stock - 1
    db2.close()


def test_webhook_cancelled_updates_status(client, seed_db):
    from tests.conftest import SessionTest
    from sqlalchemy import select
    db = SessionTest()
    product = seed_db["products"][0]
    order, _, _ = _create_order_with_payment(db, product.slug, 1, product.stock)
    db.close()

    assert _post(client, "cancelled").status_code == 200
    db2 = SessionTest()
    assert db2.scalar(select(Order).where(Order.id == order.id)).status == "cancelled"
    db2.close()


def test_webhook_unknown_type_returns_200(client, seed_db):
    r = client.post("/api/payments/mercadopago/webhook",
                    json={"type": "merchant_order", "data": {"id": "999"}, "action": "other"},
                    headers=_headers("999"))
    assert r.status_code == 200


# ── Segurança do webhook ──────────────────────────────────────────────────────

def _setup(seed_db):
    from tests.conftest import SessionTest
    db = SessionTest()
    product = seed_db["products"][0]
    order, payment, _ = _create_order_with_payment(db, product.slug, 1, product.stock)
    total, oid = float(order.total), order.id
    db.close()
    return total, oid


def _status_pedido(oid):
    from tests.conftest import SessionTest
    from sqlalchemy import select
    db = SessionTest()
    st = db.scalar(select(Order).where(Order.id == oid)).status
    db.close()
    return st


def test_webhook_sem_assinatura_e_recusado_e_nao_marca_pago(client, seed_db):
    total, oid = _setup(seed_db)
    r = _post(client, "approved", amount=total, headers={})
    assert r.status_code == 401
    assert _status_pedido(oid) == "pending"


def test_webhook_assinatura_forjada_e_recusada(client, seed_db):
    total, oid = _setup(seed_db)
    r = _post(client, "approved", amount=total, headers=_headers("PAY-TEST-001", secret="outro-segredo"))
    assert r.status_code == 401
    assert _status_pedido(oid) == "pending"


def test_webhook_assinatura_antiga_e_recusada(client, seed_db):
    total, oid = _setup(seed_db)
    r = _post(client, "approved", amount=total, headers=_headers("PAY-TEST-001", ts=int(time.time()) - 7200))
    assert r.status_code == 401
    assert _status_pedido(oid) == "pending"


def test_status_do_corpo_e_ignorado_vale_o_do_mercado_pago(client, seed_db):
    total, oid = _setup(seed_db)
    # corpo diz "approved", mas o Mercado Pago diz "pending": não pode virar pago
    r = _post(client, "pending", amount=total, body_status="approved")
    assert r.status_code == 200
    assert _status_pedido(oid) == "pending"


def test_valor_divergente_nao_marca_pago(client, seed_db):
    total, oid = _setup(seed_db)
    r = _post(client, "approved", amount=total - 1)
    assert r.status_code == 422
    assert _status_pedido(oid) == "pending"


def test_webhook_sem_segredo_configurado_falha_fechado(client, seed_db, monkeypatch):
    from app.config import settings
    monkeypatch.setattr(settings, "mp_webhook_secret", "")
    total, oid = _setup(seed_db)
    r = _post(client, "approved", amount=total)
    assert r.status_code == 503
    assert _status_pedido(oid) == "pending"
