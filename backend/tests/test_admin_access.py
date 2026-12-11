"""Testa que rotas de admin bloqueiam não-admins e permitem admins."""
import pytest
from sqlalchemy import select
from app.models.user import User
from app.core.security import hash_password


def _make_user(db, email, is_admin=False):
    u = User(name="Test", email=email, password_hash=hash_password("Senha@12345"), is_admin=is_admin)
    db.add(u)
    db.commit()
    return u


def _login(client, email):
    r = client.post("/api/auth/login", json={"email": email, "password": "Senha@12345"})
    return r.json()["access_token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


# ── Proteção básica ───────────────────────────────────────────────────────────

def test_admin_route_requires_auth(client):
    r = client.get("/api/admin/products")
    assert r.status_code == 401


def test_admin_route_blocks_regular_user(client):
    from tests.conftest import SessionTest
    db = SessionTest()
    _make_user(db, "regular@ex.com", is_admin=False)
    db.close()
    token = _login(client, "regular@ex.com")
    r = client.get("/api/admin/products", headers=_auth(token))
    assert r.status_code == 403


def test_admin_route_allows_admin_user(client, seed_db):
    from tests.conftest import SessionTest
    db = SessionTest()
    _make_user(db, "admin@ex.com", is_admin=True)
    db.close()
    token = _login(client, "admin@ex.com")
    r = client.get("/api/admin/products", headers=_auth(token))
    assert r.status_code == 200


def test_admin_can_see_all_products_including_inactive(client, seed_db):
    from tests.conftest import SessionTest
    from app.models.product import Product
    db = SessionTest()
    _make_user(db, "admin2@ex.com", is_admin=True)
    # desativa um produto
    p = db.scalar(select(Product).where(Product.slug == seed_db["products"][0].slug))
    p.is_active = False
    db.commit()
    db.close()

    token = _login(client, "admin2@ex.com")
    r = client.get("/api/admin/products", headers=_auth(token))
    assert r.status_code == 200
    slugs = [p["slug"] for p in r.json()["items"]]
    assert seed_db["products"][0].slug in slugs  # inativo aparece para admin
