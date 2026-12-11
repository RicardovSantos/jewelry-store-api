import pytest

_SHIPPING = {
    "cep": "01310-100", "street": "Av. Paulista", "number": "1000",
    "complement": "", "neighborhood": "Bela Vista", "city": "São Paulo", "state": "SP",
}
_CUSTOMER = {
    "name": "Ana Silva", "email": "ana@ex.com", "phone": "11999999999", "cpf": "000.000.000-00",
}


def _order_payload(items, coupon_code=None, **override):
    payload = {**_CUSTOMER, **_SHIPPING, "items": items}
    if coupon_code:
        payload["coupon_code"] = coupon_code
    payload.update(override)
    return payload


def _register_and_login(client, email="buyer@ex.com"):
    client.post("/api/auth/register", json={"name": "Buyer", "email": email, "password": "Senha@12345"})
    r = client.post("/api/auth/login", json={"email": email, "password": "Senha@12345"})
    return r.json()["access_token"]


# ── Criação básica ────────────────────────────────────────────────────────────

def test_create_order_guest(client, seed_db):
    slug = seed_db["products"][0].slug
    r = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 2}]))
    assert r.status_code == 201
    data = r.json()
    assert data["status"] == "pending"
    assert len(data["items"]) == 1
    assert data["items"][0]["quantity"] == 2
    assert data["subtotal"] > 0
    assert data["total"] == pytest.approx(data["subtotal"])


def test_create_order_logged_in(client, seed_db):
    token = _register_and_login(client)
    slug = seed_db["products"][0].slug
    r = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}]),
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    assert r.json()["status"] == "pending"


def test_create_order_multiple_items(client, seed_db):
    s1 = seed_db["products"][0].slug
    s2 = seed_db["products"][1].slug
    r = client.post("/api/orders", json=_order_payload([
        {"slug": s1, "qty": 1}, {"slug": s2, "qty": 3},
    ]))
    assert r.status_code == 201
    data = r.json()
    assert len(data["items"]) == 2
    expected_subtotal = (seed_db["products"][0].price * 1) + (seed_db["products"][1].price * 3)
    assert data["subtotal"] == pytest.approx(float(expected_subtotal))


# ── Validação de estoque ──────────────────────────────────────────────────────

def test_out_of_stock_returns_409(client, seed_db):
    slug = seed_db["products"][2].slug  # stock=0 no seed
    r = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}]))
    assert r.status_code == 409


def test_qty_exceeds_stock_returns_409(client, seed_db):
    p = seed_db["products"][0]  # stock=10
    r = client.post("/api/orders", json=_order_payload([{"slug": p.slug, "qty": 50}]))
    assert r.status_code == 409


# ── Cupom no pedido ───────────────────────────────────────────────────────────

def test_create_order_with_valid_coupon(client, seed_db):
    from datetime import datetime, timedelta, timezone
    from tests.conftest import SessionTest
    from app.models.coupon import Coupon
    db = SessionTest()
    db.add(Coupon(code="DESC10", discount_type="percent", discount_value=10,
                  valid_from=datetime.now(timezone.utc) - timedelta(days=1), is_active=True))
    db.commit()
    db.close()

    slug = seed_db["products"][0].slug
    r = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}], coupon_code="DESC10"))
    assert r.status_code == 201
    data = r.json()
    expected_discount = round(float(seed_db["products"][0].price) * 0.10, 2)
    assert data["discount_total"] == pytest.approx(expected_discount)
    assert data["total"] == pytest.approx(data["subtotal"] - expected_discount)


# ── Consulta de pedido ────────────────────────────────────────────────────────

def test_get_order_by_id(client, seed_db):
    slug = seed_db["products"][0].slug
    created = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}])).json()
    r = client.get(f"/api/orders/{created['id']}", headers={"X-Order-Token": created["order_token"]})
    assert r.status_code == 200
    assert r.json()["id"] == created["id"]


def test_get_order_not_found(client, seed_db):
    r = client.get("/api/orders/99999")
    assert r.status_code == 404


def test_list_my_orders(client, seed_db):
    token = _register_and_login(client, "orders_user@ex.com")
    slug = seed_db["products"][0].slug
    client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}]),
                headers={"Authorization": f"Bearer {token}"})
    r = client.get("/api/orders", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_snapshot_fields_present(client, seed_db):
    slug = seed_db["products"][0].slug
    r = client.post("/api/orders", json=_order_payload([{"slug": slug, "qty": 1}]))
    item = r.json()["items"][0]
    assert "product_name" in item
    assert "unit_price" in item
    assert "line_total" in item
