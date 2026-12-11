import pytest


# ─── Register ───────────────────────────────────────────────────────────────

def test_register_creates_user(client):
    r = client.post("/api/auth/register", json={
        "name": "Ana Silva",
        "email": "ana@example.com",
        "password": "Senha@12345",
    })
    assert r.status_code == 201
    data = r.json()
    assert data["email"] == "ana@example.com"
    assert data["name"] == "Ana Silva"
    assert "password" not in data
    assert "hashed_password" not in data


def test_register_duplicate_email_returns_409(client):
    payload = {"name": "Bob", "email": "bob@example.com", "password": "Senha@12345"}
    client.post("/api/auth/register", json=payload)
    r = client.post("/api/auth/register", json=payload)
    assert r.status_code == 409


def test_register_invalid_email_returns_422(client):
    r = client.post("/api/auth/register", json={
        "name": "X", "email": "nao-e-email", "password": "Senha@12345",
    })
    assert r.status_code == 422


# ─── Login ───────────────────────────────────────────────────────────────────

def test_login_returns_tokens(client):
    client.post("/api/auth/register", json={
        "name": "Carol", "email": "carol@example.com", "password": "Senha@12345",
    })
    r = client.post("/api/auth/login", json={
        "email": "carol@example.com", "password": "Senha@12345",
    })
    assert r.status_code == 200
    data = r.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password_returns_401(client):
    client.post("/api/auth/register", json={
        "name": "Dan", "email": "dan@example.com", "password": "Senha@12345",
    })
    r = client.post("/api/auth/login", json={
        "email": "dan@example.com", "password": "errada",
    })
    assert r.status_code == 401


def test_login_unknown_email_returns_401(client):
    r = client.post("/api/auth/login", json={
        "email": "ghost@example.com", "password": "qualquer",
    })
    assert r.status_code == 401


# ─── /me ─────────────────────────────────────────────────────────────────────

def test_me_returns_current_user(client):
    client.post("/api/auth/register", json={
        "name": "Eve", "email": "eve@example.com", "password": "Senha@12345",
    })
    login = client.post("/api/auth/login", json={
        "email": "eve@example.com", "password": "Senha@12345",
    })
    token = login.json()["access_token"]
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["email"] == "eve@example.com"


def test_me_without_token_returns_401(client):
    r = client.get("/api/auth/me")
    assert r.status_code == 401


def test_me_with_invalid_token_returns_401(client):
    r = client.get("/api/auth/me", headers={"Authorization": "Bearer token.invalido"})
    assert r.status_code == 401


# ─── Refresh ─────────────────────────────────────────────────────────────────

def test_refresh_returns_new_access_token(client):
    client.post("/api/auth/register", json={
        "name": "Frank", "email": "frank@example.com", "password": "Senha@12345",
    })
    login = client.post("/api/auth/login", json={
        "email": "frank@example.com", "password": "Senha@12345",
    })
    refresh_token = login.json()["refresh_token"]
    r = client.post("/api/auth/refresh", json={"refresh_token": refresh_token})
    assert r.status_code == 200
    assert "access_token" in r.json()
