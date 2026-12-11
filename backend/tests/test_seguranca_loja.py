"""Regressões das correções de segurança (cada teste cobre uma falha real da versão anterior)."""
import pytest
from sqlalchemy import select

from app.core.security import create_access_token, create_order_token, create_refresh_token, hash_password
from app.models.user import User
from tests.conftest import SessionTest

SENHA = "Senha@12345"


def _payload(items):
    return {"name": "Cliente", "email": "c@example.com", "cep": "01000-000", "street": "Rua A",
            "number": "1", "neighborhood": "Centro", "city": "SP", "state": "SP", "items": items}


def _user(email, admin=False):
    db = SessionTest()
    u = User(name="U", email=email, password_hash=hash_password(SENHA), is_admin=admin)
    db.add(u)
    db.commit()
    uid = u.id
    db.close()
    return uid


def _login(client, email):
    return client.post("/api/auth/login", json={"email": email, "password": SENHA}).json()["access_token"]


def _pedido(client, seed_db, headers=None):
    r = client.post("/api/orders", json=_payload([{"slug": seed_db["products"][0].slug, "qty": 1}]), headers=headers or {})
    assert r.status_code == 201
    return r.json()


# ── Quantidade / entrada ──────────────────────────────────────────────────────

@pytest.mark.parametrize("qty", [0, -1, -100, 51])
def test_quantidade_invalida_e_recusada(client, seed_db, qty):
    r = client.post("/api/orders", json=_payload([{"slug": seed_db["products"][0].slug, "qty": qty}]))
    assert r.status_code == 422


def test_pedido_sem_itens_e_recusado(client, seed_db):
    assert client.post("/api/orders", json=_payload([])).status_code == 422


def test_qtd_negativa_nao_gera_total_negativo(client, seed_db):
    items = [{"slug": seed_db["products"][0].slug, "qty": 1}, {"slug": seed_db["products"][1].slug, "qty": -5}]
    assert client.post("/api/orders", json=_payload(items)).status_code == 422


# ── Acesso ao pedido (IDOR) ───────────────────────────────────────────────────

def test_pedido_sem_token_da_404(client, seed_db):
    p = _pedido(client, seed_db)
    assert client.get(f"/api/orders/{p['id']}").status_code == 404


def test_pedido_com_token_correto_le(client, seed_db):
    p = _pedido(client, seed_db)
    r = client.get(f"/api/orders/{p['id']}", headers={"X-Order-Token": p["order_token"]})
    assert r.status_code == 200 and r.json()["id"] == p["id"]


def test_token_de_outro_pedido_nao_vale(client, seed_db):
    a, b = _pedido(client, seed_db), _pedido(client, seed_db)
    r = client.get(f"/api/orders/{a['id']}", headers={"X-Order-Token": b["order_token"]})
    assert r.status_code == 404


def test_ids_sequenciais_nao_vazam_pedidos_alheios(client, seed_db):
    p = _pedido(client, seed_db)
    for i in range(1, p["id"] + 3):
        assert client.get(f"/api/orders/{i}").status_code == 404


def test_usuario_logado_so_le_o_proprio_pedido(client, seed_db):
    _user("dono@example.com"), _user("outro@example.com"), _user("adm@example.com", admin=True)
    dono, outro, adm = (_login(client, e) for e in ("dono@example.com", "outro@example.com", "adm@example.com"))
    p = _pedido(client, seed_db, headers={"Authorization": f"Bearer {dono}"})
    url = f"/api/orders/{p['id']}"
    assert client.get(url, headers={"Authorization": f"Bearer {dono}"}).status_code == 200
    assert client.get(url, headers={"Authorization": f"Bearer {outro}"}).status_code == 404
    assert client.get(url, headers={"Authorization": f"Bearer {adm}"}).status_code == 200


def test_pagar_pedido_exige_acesso(client, seed_db):
    p = _pedido(client, seed_db)
    r = client.post(f"/api/orders/{p['id']}/pay", json={"method": "pix"})
    assert r.status_code == 404


def test_metodo_de_pagamento_invalido(client, seed_db):
    p = _pedido(client, seed_db)
    r = client.post(f"/api/orders/{p['id']}/pay", json={"method": "x"}, headers={"X-Order-Token": p["order_token"]})
    assert r.status_code == 422


# ── Tipos de token ────────────────────────────────────────────────────────────

def test_refresh_token_nao_serve_como_access(client):
    uid = _user("t@example.com")
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {create_refresh_token(str(uid))}"})
    assert r.status_code == 401


def test_token_de_pedido_nao_serve_como_access(client):
    uid = _user("t2@example.com")
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {create_order_token(uid)}"})
    assert r.status_code == 401


def test_access_token_nao_serve_para_refresh(client):
    uid = _user("t3@example.com")
    r = client.post("/api/auth/refresh", json={"refresh_token": create_access_token(str(uid))})
    assert r.status_code == 401


def test_access_token_valido_funciona(client):
    uid = _user("t4@example.com")
    r = client.get("/api/auth/me", headers={"Authorization": f"Bearer {create_access_token(str(uid))}"})
    assert r.status_code == 200


# ── Senha, login e limite ─────────────────────────────────────────────────────

def test_senha_curta_no_cadastro_e_recusada(client):
    r = client.post("/api/auth/register", json={"name": "A", "email": "a@example.com", "password": "curta"})
    assert r.status_code == 422


def test_cadastro_nao_permite_virar_admin(client):
    r = client.post("/api/auth/register", json={"name": "A", "email": "adm2@example.com",
                                                "password": SENHA, "is_admin": True})
    assert r.status_code == 201 and r.json()["is_admin"] is False


def test_cinco_falhas_bloqueiam_o_login_ate_com_senha_certa(client):
    _user("alvo@example.com")
    for _ in range(5):
        assert client.post("/api/auth/login", json={"email": "alvo@example.com", "password": "errada-errada"}).status_code == 401
    assert client.post("/api/auth/login", json={"email": "alvo@example.com", "password": SENHA}).status_code == 429


def test_login_ok_nao_e_bloqueado_por_falhas_de_outro_email(client):
    _user("ok@example.com")
    for _ in range(5):
        client.post("/api/auth/login", json={"email": "nao-existe@example.com", "password": "xxxxxxxxxx"})
    assert client.post("/api/auth/login", json={"email": "ok@example.com", "password": SENHA}).status_code == 200


def test_mesma_resposta_para_usuario_inexistente_e_senha_errada(client):
    _user("existe@example.com")
    a = client.post("/api/auth/login", json={"email": "existe@example.com", "password": "errada-errada"})
    b = client.post("/api/auth/login", json={"email": "fantasma@example.com", "password": "errada-errada"})
    assert (a.status_code, a.json()) == (b.status_code, b.json())


# ── Configuração e seed ───────────────────────────────────────────────────────

def test_jwt_secret_curto_impede_inicio():
    from app.config import Settings
    with pytest.raises(Exception):
        Settings(database_url="sqlite://", jwt_secret="curto")


def test_jwt_secret_ausente_impede_inicio(monkeypatch):
    from app.config import Settings
    monkeypatch.delenv("JWT_SECRET", raising=False)
    with pytest.raises(Exception):
        Settings(_env_file=None, database_url="sqlite://")


def test_seed_nao_cria_admin_sem_variaveis(monkeypatch):
    from app import seed
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    db = SessionTest()
    seed._criar_admin_do_ambiente(db)
    db.commit()
    assert db.scalar(select(User).where(User.is_admin == True)) is None  # noqa: E712
    db.close()


def test_seed_recusa_senha_curta_de_admin(monkeypatch):
    from app import seed
    monkeypatch.setenv("ADMIN_EMAIL", "adm@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "curta123")
    db = SessionTest()
    seed._criar_admin_do_ambiente(db)
    db.commit()
    assert db.scalar(select(User).where(User.is_admin == True)) is None  # noqa: E712
    db.close()


def test_seed_cria_admin_do_ambiente_uma_vez(monkeypatch):
    from app import seed
    monkeypatch.setenv("ADMIN_EMAIL", "adm@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "uma-senha-longa-123")
    db = SessionTest()
    seed._criar_admin_do_ambiente(db)
    db.commit()
    seed._criar_admin_do_ambiente(db)
    db.commit()
    assert len(db.scalars(select(User).where(User.is_admin == True)).all()) == 1  # noqa: E712
    db.close()


def test_cupom_conta_uso(client, seed_db):
    from app.models.coupon import Coupon
    db = SessionTest()
    db.add(Coupon(code="UNICO", discount_type="percent", discount_value=10, usage_limit=1, is_active=True))
    db.commit()
    db.close()
    p1 = client.post("/api/orders", json={**_payload([{"slug": seed_db["products"][0].slug, "qty": 1}]), "coupon_code": "UNICO"}).json()
    p2 = client.post("/api/orders", json={**_payload([{"slug": seed_db["products"][0].slug, "qty": 1}]), "coupon_code": "UNICO"}).json()
    assert p1["discount_total"] > 0 and p2["discount_total"] == 0
