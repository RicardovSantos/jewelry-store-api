import pytest
from unittest.mock import patch, MagicMock
from app.services.payment_mercadopago import create_payment
from app.models.order import Order, Payment


def _make_order():
    return Order(
        id=1,
        customer_name="Ana",
        customer_email="ana@ex.com",
        customer_cpf="000.000.000-00",
        total=100.0,
        status="pending",
    )


# ── PIX ───────────────────────────────────────────────────────────────────────

def test_create_pix_payment_returns_qr_data(seed_db):
    order = _make_order()
    mock_response = {
        "status": 201,
        "response": {
            "id": "PAY-123",
            "status": "pending",
            "point_of_interaction": {
                "transaction_data": {
                    "qr_code": "00020101...",
                    "qr_code_base64": "base64==",
                }
            },
        },
    }

    from tests.conftest import SessionTest
    db = SessionTest()

    with patch("app.services.payment_mercadopago.sdk") as mock_sdk:
        mock_sdk.payment().create.return_value = mock_response
        result = create_payment(order, "pix", db)

    assert result["method"] == "pix"
    assert result["qr_code"] == "00020101..."
    assert result["qr_code_base64"] == "base64=="
    assert result["provider_payment_id"] == "PAY-123"

    payment = db.query(Payment).filter_by(order_id=1).first()
    assert payment is not None
    assert payment.method == "pix"
    assert payment.status == "pending"
    db.close()


# ── Cartão ────────────────────────────────────────────────────────────────────

def test_create_card_payment_returns_preference(seed_db):
    order = _make_order()
    mock_response = {
        "status": 201,
        "response": {
            "id": "PREF-456",
            "init_point": "https://www.mercadopago.com.br/checkout/v1/redirect?pref_id=PREF-456",
        },
    }

    from tests.conftest import SessionTest
    db = SessionTest()

    with patch("app.services.payment_mercadopago.sdk") as mock_sdk:
        mock_sdk.preference().create.return_value = mock_response
        result = create_payment(order, "card", db)

    assert result["method"] == "card"
    assert "init_point" in result
    assert result["provider_payment_id"] == "PREF-456"
    db.close()


# ── Erro da API ───────────────────────────────────────────────────────────────

def test_payment_api_error_raises(seed_db):
    order = _make_order()
    mock_response = {"status": 400, "response": {"message": "Bad request"}}

    from tests.conftest import SessionTest
    db = SessionTest()

    with patch("app.services.payment_mercadopago.sdk") as mock_sdk:
        mock_sdk.payment().create.return_value = mock_response
        with pytest.raises(Exception, match="Mercado Pago"):
            create_payment(order, "pix", db)
    db.close()
