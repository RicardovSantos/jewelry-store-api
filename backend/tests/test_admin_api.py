"""Testes de CRUD da API de administração (requer usuário admin)."""
import pytest
from app.models.user import User
from app.core.security import hash_password


def _make_admin(db, email="adm@ex.com"):
    u = User(name="Admin", email=email, password_hash=hash_password("Admin@123456"), is_admin=True)
    db.add(u)
    db.commit()
    return u


def _token(client, email="adm@ex.com"):
    r = client.post("/api/auth/login", json={"email": email, "password": "Admin@123456"})
    return r.json()["access_token"]


def _h(token):
    return {"Authorization": f"Bearer {token}"}


def _setup_admin(client):
    from tests.conftest import SessionTest
    db = SessionTest()
    _make_admin(db)
    db.close()
    return _token(client)


# ── Produtos ──────────────────────────────────────────────────────────────────

_NEW_PRODUCT = {
    "name": "Anel Ouro 18k",
    "slug": "anel-ouro-18k",
    "description": "Anel delicado folheado",
    "price": 89.90,
    "compare_at_price": None,
    "sku": "SKU-ADM-001",
    "stock": 20,
    "is_new": True,
    "is_bestseller": False,
    "is_waterproof": False,
    "category_ids": [],
    "collection_ids": [],
}


def test_admin_create_product(client, seed_db):
    token = _setup_admin(client)
    r = client.post("/api/admin/products", json=_NEW_PRODUCT, headers=_h(token))
    assert r.status_code == 201
    data = r.json()
    assert data["slug"] == "anel-ouro-18k"
    assert data["price"] == pytest.approx(89.90)


def test_admin_update_product(client, seed_db):
    token = _setup_admin(client)
    slug = seed_db["products"][0].slug
    r = client.put(f"/api/admin/products/{slug}",
                   json={**_NEW_PRODUCT, "slug": slug, "name": "Nome Atualizado", "sku": "SKU-UPD"},
                   headers=_h(token))
    assert r.status_code == 200
    assert r.json()["name"] == "Nome Atualizado"


def test_admin_deactivate_product(client, seed_db):
    token = _setup_admin(client)
    slug = seed_db["products"][0].slug
    r = client.patch(f"/api/admin/products/{slug}/deactivate", headers=_h(token))
    assert r.status_code == 200
    assert r.json()["is_active"] is False
    # produto desativado não aparece no catálogo público
    pub = client.get(f"/api/products/{slug}")
    assert pub.status_code == 404


# ── Categorias ────────────────────────────────────────────────────────────────

def test_admin_create_category(client, seed_db):
    token = _setup_admin(client)
    r = client.post("/api/admin/categories",
                    json={"name": "Tiaras", "slug": "tiaras", "display_order": 10, "image_url": ""},
                    headers=_h(token))
    assert r.status_code == 201
    assert r.json()["slug"] == "tiaras"


def test_admin_update_category(client, seed_db):
    token = _setup_admin(client)
    cat_id = seed_db["categories"][0].id
    r = client.put(f"/api/admin/categories/{cat_id}",
                   json={"name": "Colares Premium", "slug": "colares-premium",
                         "display_order": 1, "image_url": ""},
                   headers=_h(token))
    assert r.status_code == 200
    assert r.json()["name"] == "Colares Premium"


# ── Coleções ─────────────────────────────────────────────────────────────────

def test_admin_create_collection(client, seed_db):
    token = _setup_admin(client)
    r = client.post("/api/admin/collections",
                    json={"name": "Dia das Mães", "slug": "dia-das-maes",
                          "display_order": 5, "image_url": ""},
                    headers=_h(token))
    assert r.status_code == 201
    assert r.json()["slug"] == "dia-das-maes"


# ── Cupons ────────────────────────────────────────────────────────────────────

def test_admin_create_coupon(client, seed_db):
    token = _setup_admin(client)
    r = client.post("/api/admin/coupons",
                    json={"code": "ADMIN20", "discount_type": "percent",
                          "discount_value": 20, "min_order_total": 0,
                          "usage_limit": None, "is_active": True},
                    headers=_h(token))
    assert r.status_code == 201
    assert r.json()["code"] == "ADMIN20"


def test_admin_deactivate_coupon(client, seed_db):
    from tests.conftest import SessionTest
    from app.models.coupon import Coupon
    db = SessionTest()
    db.add(Coupon(code="VELHA10", discount_type="percent", discount_value=10, is_active=True))
    db.commit()
    db.close()

    token = _setup_admin(client)
    r = client.patch("/api/admin/coupons/VELHA10/deactivate", headers=_h(token))
    assert r.status_code == 200
    assert r.json()["is_active"] is False


# ── Pedidos ───────────────────────────────────────────────────────────────────

def test_admin_list_orders(client, seed_db):
    # cria um pedido primeiro
    slug = seed_db["products"][0].slug
    client.post("/api/orders", json={
        "name": "Teste", "email": "t@ex.com", "phone": "", "cpf": "",
        "cep": "01310-100", "street": "Av. P", "number": "1",
        "complement": "", "neighborhood": "BV", "city": "SP", "state": "SP",
        "items": [{"slug": slug, "qty": 1}],
    })
    token = _setup_admin(client)
    r = client.get("/api/admin/orders", headers=_h(token))
    assert r.status_code == 200
    assert len(r.json()) >= 1


# ── Newsletter ────────────────────────────────────────────────────────────────

def test_admin_list_newsletter_subscribers(client, seed_db):
    client.post("/api/newsletter", json={"email": "fan@bijou.com"})
    token = _setup_admin(client)
    r = client.get("/api/admin/newsletter", headers=_h(token))
    assert r.status_code == 200
    emails = [s["email"] for s in r.json()]
    assert "fan@bijou.com" in emails
