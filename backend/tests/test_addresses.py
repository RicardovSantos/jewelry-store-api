import pytest


# ── helpers ──────────────────────────────────────────────────────────────────

def _register_and_login(client, email="user@ex.com", password="Senha@12345"):
    client.post("/api/auth/register", json={"name": "User", "email": email, "password": password})
    r = client.post("/api/auth/login", json={"email": email, "password": password})
    return r.json()["access_token"]


_ADDR = {
    "cep": "01310-100",
    "street": "Av. Paulista",
    "number": "1000",
    "complement": "Apto 42",
    "neighborhood": "Bela Vista",
    "city": "São Paulo",
    "state": "SP",
    "is_default": True,
}


# ── CRUD básico ───────────────────────────────────────────────────────────────

def test_create_address(client):
    token = _register_and_login(client)
    r = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 201
    data = r.json()
    assert data["street"] == "Av. Paulista"
    assert data["state"] == "SP"
    assert "id" in data


def test_list_addresses_returns_own(client):
    token = _register_and_login(client)
    client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token}"})
    r = client.get("/api/addresses", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()) == 1


def test_get_address_by_id(client):
    token = _register_and_login(client)
    created = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token}"}).json()
    r = client.get(f"/api/addresses/{created['id']}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["id"] == created["id"]


def test_update_address(client):
    token = _register_and_login(client)
    created = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token}"}).json()
    r = client.put(
        f"/api/addresses/{created['id']}",
        json={**_ADDR, "number": "2000"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    assert r.json()["number"] == "2000"


def test_delete_address(client):
    token = _register_and_login(client)
    created = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token}"}).json()
    r = client.delete(f"/api/addresses/{created['id']}", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 204
    # confirma que sumiu
    r2 = client.get("/api/addresses", headers={"Authorization": f"Bearer {token}"})
    assert len(r2.json()) == 0


# ── Isolamento entre usuários ─────────────────────────────────────────────────

def test_cannot_read_other_users_address(client):
    token_a = _register_and_login(client, "a@ex.com")
    token_b = _register_and_login(client, "b@ex.com")
    created = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token_a}"}).json()
    r = client.get(f"/api/addresses/{created['id']}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 404


def test_cannot_delete_other_users_address(client):
    token_a = _register_and_login(client, "c@ex.com")
    token_b = _register_and_login(client, "d@ex.com")
    created = client.post("/api/addresses", json=_ADDR, headers={"Authorization": f"Bearer {token_a}"}).json()
    r = client.delete(f"/api/addresses/{created['id']}", headers={"Authorization": f"Bearer {token_b}"})
    assert r.status_code == 404


# ── Autenticação obrigatória ──────────────────────────────────────────────────

def test_list_addresses_requires_auth(client):
    r = client.get("/api/addresses")
    assert r.status_code == 401
