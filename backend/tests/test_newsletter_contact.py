def test_newsletter_subscribe(client):
    r = client.post("/api/newsletter", json={"email": "fã@bijou.com.br"})
    assert r.status_code == 201


def test_newsletter_duplicate_returns_409(client):
    client.post("/api/newsletter", json={"email": "dup@bijou.com.br"})
    r = client.post("/api/newsletter", json={"email": "dup@bijou.com.br"})
    assert r.status_code == 409


def test_newsletter_invalid_email_returns_422(client):
    r = client.post("/api/newsletter", json={"email": "nao-e-email"})
    assert r.status_code == 422


def test_contact_sends_message(client):
    r = client.post("/api/contact", json={
        "name": "Maria",
        "email": "maria@ex.com",
        "message": "Olá, tenho uma dúvida!",
    })
    assert r.status_code == 200
    assert r.json()["ok"] is True


def test_contact_missing_message_returns_422(client):
    r = client.post("/api/contact", json={"name": "X", "email": "x@ex.com"})
    assert r.status_code == 422
