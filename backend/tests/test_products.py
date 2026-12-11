import pytest


def test_list_products_returns_all(client, seed_db):
    r = client.get("/api/products")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert data["total"] == 3


def test_list_products_filters_by_collection(client, seed_db):
    r = client.get("/api/products?collection=lancamentos")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 2
    for p in data["items"]:
        slugs = [c["slug"] for c in p["collections"]]
        assert "lancamentos" in slugs


def test_list_products_filters_by_category(client, seed_db):
    r = client.get("/api/products?category=brincos")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert data["items"][0]["slug"] == "brinco-esfera"


def test_list_products_filters_waterproof(client, seed_db):
    r = client.get("/api/products?waterproof=true")
    assert r.status_code == 200
    # nenhum produto waterproof no seed de teste
    assert r.json()["total"] == 0


def test_list_products_search_by_name(client, seed_db):
    r = client.get("/api/products?q=choker")
    assert r.status_code == 200
    data = r.json()
    assert data["total"] == 1
    assert "choker" in data["items"][0]["name"].lower()


def test_list_products_sort_price_asc(client, seed_db):
    r = client.get("/api/products?sort=price_asc")
    assert r.status_code == 200
    prices = [p["price"] for p in r.json()["items"]]
    assert prices == sorted(prices)


def test_list_products_sort_price_desc(client, seed_db):
    r = client.get("/api/products?sort=price_desc")
    assert r.status_code == 200
    prices = [p["price"] for p in r.json()["items"]]
    assert prices == sorted(prices, reverse=True)


def test_list_products_pagination(client, seed_db):
    r = client.get("/api/products?page=1&page_size=2")
    assert r.status_code == 200
    data = r.json()
    assert len(data["items"]) == 2
    assert data["total_pages"] == 2


def test_get_product_by_slug(client, seed_db):
    r = client.get("/api/products/choker-ouro")
    assert r.status_code == 200
    p = r.json()
    assert p["slug"] == "choker-ouro"
    assert p["price"] == pytest.approx(34.90)
    assert "description" in p
    assert "sku" in p
    assert len(p["images"]) == 1


def test_get_product_not_found(client, seed_db):
    r = client.get("/api/products/nao-existe")
    assert r.status_code == 404


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}
