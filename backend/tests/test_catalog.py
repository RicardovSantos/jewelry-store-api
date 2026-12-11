def test_list_categories(client, seed_db):
    r = client.get("/api/categories")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 2
    slugs = [c["slug"] for c in data]
    assert "colares" in slugs
    assert "brincos" in slugs


def test_list_collections(client, seed_db):
    r = client.get("/api/collections")
    assert r.status_code == 200
    data = r.json()
    assert len(data) == 2
    slugs = [c["slug"] for c in data]
    assert "lancamentos" in slugs
    assert "mais-vendidos" in slugs


def test_categories_empty_when_no_data(client):
    r = client.get("/api/categories")
    assert r.status_code == 200
    assert r.json() == []
