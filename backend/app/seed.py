"""
Seed idempotente de dados demo para desenvolvimento.
Uso: python -m app.seed
"""
from app.database import Base, _get_engine, _get_session_local
from app.models import Category, Collection, Product, ProductImage  # noqa — registra modelos
from app.models.user import User
from app.core.security import hash_password

import os

_TRUE = {"1", "true", "yes", "sim"}

CATEGORIES = [
    {"name": "Colares",   "slug": "colares",   "display_order": 1, "image_url": "/assets/img/cat-colares.svg"},
    {"name": "Brincos",   "slug": "brincos",   "display_order": 2, "image_url": "/assets/img/cat-brincos.svg"},
    {"name": "Pulseiras", "slug": "pulseiras", "display_order": 3, "image_url": "/assets/img/cat-pulseiras.svg"},
    {"name": "Anéis",     "slug": "aneis",     "display_order": 4, "image_url": "/assets/img/cat-aneis.svg"},
    {"name": "Conjuntos", "slug": "conjuntos", "display_order": 5, "image_url": "/assets/img/cat-conjuntos.svg"},
    {"name": "Relógios",  "slug": "relogios",  "display_order": 6, "image_url": "/assets/img/cat-relogios.svg"},
    {"name": "Óculos",    "slug": "oculos",    "display_order": 7, "image_url": "/assets/img/cat-oculos.svg"},
]

COLLECTIONS = [
    {"name": "Lançamentos",          "slug": "lancamentos",   "display_order": 1},
    {"name": "Mais Vendidos",         "slug": "mais-vendidos", "display_order": 2},
    {"name": "Copa 26",               "slug": "copa-26",       "display_order": 3},
    {"name": "Desapego das Favoritas","slug": "desapego",      "display_order": 4},
]

PRODUCTS = [
    {
        "name": "Choker Folheado a Ouro 18K Grumet Chapeado",
        "slug": "choker-folheado-ouro-grumet", "price": 34.90, "sku": "SKU-001",
        "stock": 15, "is_new": True, "description": "Choker delicado folheado a ouro 18k, modelo grumet chapeado.",
        "categories": ["colares"], "collections": ["lancamentos"],
        "images": [{"url": "/assets/img/prod-01.svg", "alt": "Choker Ouro 18K"}],
    },
    {
        "name": "Pulseira Folheada a Ouro 18K Elo Cadeado",
        "slug": "pulseira-ouro-elo-cadeado", "price": 29.90, "sku": "SKU-002",
        "stock": 8, "is_new": True, "description": "Pulseira elo cadeado folheada a ouro 18k.",
        "categories": ["pulseiras"], "collections": ["lancamentos"],
        "images": [{"url": "/assets/img/prod-02.svg", "alt": "Pulseira Elo Cadeado"}],
    },
    {
        "name": "Choker Folheado a Ouro 18K Escamas",
        "slug": "choker-ouro-escamas", "price": 34.90, "sku": "SKU-003",
        "stock": 0, "is_new": True, "description": "Choker modelo escamas folheado a ouro 18k.",
        "categories": ["colares"], "collections": ["lancamentos"],
        "images": [{"url": "/assets/img/prod-03.svg", "alt": "Choker Escamas"}],
    },
    {
        "name": "Pulseira Folheada a Ouro 18K Tiffany Cristal",
        "slug": "pulseira-tiffany-cristal", "price": 29.90, "sku": "SKU-004",
        "stock": 20, "is_bestseller": True, "is_waterproof": True,
        "description": "Pulseira inspiração Tiffany, à prova d'água.",
        "categories": ["pulseiras"], "collections": ["mais-vendidos"],
        "images": [{"url": "/assets/img/prod-04.svg", "alt": "Pulseira Tiffany"}],
    },
    {
        "name": "Brinco Folheado Esfera C/Borda Cravejado",
        "slug": "brinco-esfera-cravejado", "price": 29.90, "sku": "SKU-005",
        "stock": 12, "is_bestseller": True,
        "description": "Brinco esfera cravejado com zircônias, folheado a ouro 18k.",
        "categories": ["brincos"], "collections": ["mais-vendidos"],
        "images": [{"url": "/assets/img/prod-05.svg", "alt": "Brinco Esfera"}],
    },
    {
        "name": "Colar Triplo Folheado a Ouro 18K Correntes Vazado",
        "slug": "colar-triplo-camadas", "price": 54.90, "compare_at_price": 69.90, "sku": "SKU-006",
        "stock": 6, "is_bestseller": True,
        "description": "Colar triplo de correntes vazadas, folheado a ouro 18k.",
        "categories": ["colares"], "collections": ["mais-vendidos"],
        "images": [{"url": "/assets/img/prod-06.svg", "alt": "Colar Triplo"}],
    },
    {
        "name": "Conjunto Color + Brinco Folheado a Ouro 18K",
        "slug": "conjunto-color-brinco-colar", "price": 89.90, "compare_at_price": 119.90, "sku": "SKU-007",
        "stock": 3, "description": "Conjunto completo com colar e brinco folheados a ouro 18k.",
        "categories": ["conjuntos"], "collections": ["desapego"],
        "images": [{"url": "/assets/img/prod-07.svg", "alt": "Conjunto Color"}],
    },
    {
        "name": "Conjunto + Brinco Folheado a Prata 925 Flor",
        "slug": "conjunto-prata-flor", "price": 89.90, "sku": "SKU-008",
        "stock": 0, "description": "Conjunto floral folheado a prata 925.",
        "categories": ["conjuntos"], "collections": ["desapego"],
        "images": [{"url": "/assets/img/prod-08.svg", "alt": "Conjunto Prata Flor"}],
    },
    {
        "name": "Pulseira À Prova D'Água Prata Inspiração Vg Branco",
        "slug": "pulseira-prova-dagua-tiffany-branco", "price": 89.90, "sku": "SKU-009",
        "stock": 18, "is_new": True, "is_waterproof": True,
        "description": "Pulseira à prova d'água, não escurece e não altera na água.",
        "categories": ["pulseiras"], "collections": ["lancamentos"],
        "images": [{"url": "/assets/img/prod-09.svg", "alt": "Pulseira Prova D'Água"}],
    },
    {
        "name": "Pulseira À Prova D'Água Prata Inspiração Vg Rosé",
        "slug": "pulseira-prova-dagua-tiffany-rose", "price": 89.90, "sku": "SKU-010",
        "stock": 10, "is_waterproof": True,
        "description": "Pulseira rosé à prova d'água. Vai na piscina, mar e academia.",
        "categories": ["pulseiras"], "collections": ["copa-26"],
        "images": [{"url": "/assets/img/prod-10.svg", "alt": "Pulseira Rosé Prova D'Água"}],
    },
    {
        "name": "Anel Solitário Folheado a Ouro 18K Zircônia",
        "slug": "anel-solitario-ouro", "price": 39.90, "sku": "SKU-011",
        "stock": 25, "is_new": True,
        "description": "Anel solitário com zircônia central, folheado a ouro 18k.",
        "categories": ["aneis"], "collections": ["lancamentos"],
        "images": [{"url": "/assets/img/prod-11.svg", "alt": "Anel Solitário"}],
    },
    {
        "name": "Relógio Rosé Pulseira Malha Folheado 18K",
        "slug": "relogio-rose-pulseira-malha", "price": 149.90, "compare_at_price": 199.90, "sku": "SKU-012",
        "stock": 4, "is_bestseller": True, "is_waterproof": True,
        "description": "Relógio rosé com pulseira de malha fina folheada 18k.",
        "categories": ["relogios"], "collections": ["copa-26"],
        "images": [{"url": "/assets/img/prod-12.svg", "alt": "Relógio Rosé"}],
    },
]


def _criar_admin_do_ambiente(db) -> None:
    """Cria o primeiro admin a partir de ADMIN_EMAIL/ADMIN_PASSWORD, só se ainda não houver admin.

    Não existe senha padrão: sem as variáveis (ou com senha curta), nenhum admin é criado.
    """
    email = os.environ.get("ADMIN_EMAIL", "").strip()
    senha = os.environ.get("ADMIN_PASSWORD", "")
    if not email or not senha:
        return
    if len(senha) < 12:
        print("ADMIN_PASSWORD precisa ter no mínimo 12 caracteres: admin NÃO criado.")
        return
    if db.query(User).filter_by(is_admin=True).first():
        return
    db.add(User(name="Admin", email=email, password_hash=hash_password(senha), is_admin=True))
    print(f"Admin criado: {email}")


def _seed_catalogo(db) -> None:
    # Categorias (idempotente por slug)
    cat_map = {}
    for c in CATEGORIES:
        existing = db.query(Category).filter_by(slug=c["slug"]).first()
        if not existing:
            obj = Category(**c)
            db.add(obj)
            db.flush()
            cat_map[c["slug"]] = obj
        else:
            cat_map[c["slug"]] = existing

    # Coleções
    coll_map = {}
    for c in COLLECTIONS:
        existing = db.query(Collection).filter_by(slug=c["slug"]).first()
        if not existing:
            obj = Collection(**c)
            db.add(obj)
            db.flush()
            coll_map[c["slug"]] = obj
        else:
            coll_map[c["slug"]] = existing

    # Produtos
    for p in PRODUCTS:
        existing = db.query(Product).filter_by(slug=p["slug"]).first()
        if not existing:
            cats  = [cat_map[s] for s in p.pop("categories", [])]
            colls = [coll_map[s] for s in p.pop("collections", [])]
            imgs  = [ProductImage(**i, display_order=n) for n, i in enumerate(p.pop("images", []))]
            product = Product(**p)
            product.categories  = cats
            product.collections = colls
            product.images      = imgs
            db.add(product)
        else:
            # restaura as listas removidas pelo pop (produto já existe)
            p.pop("categories", None); p.pop("collections", None); p.pop("images", None)



def run():
    engine = _get_engine()
    Base.metadata.create_all(engine)
    db = _get_session_local()()
    demo = os.environ.get("SEED_DEMO_DATA", "").lower() in _TRUE

    try:
        if demo:
            _seed_catalogo(db)
        _criar_admin_do_ambiente(db)
        db.commit()
        print(f"Seed OK (catálogo demo: {'sim' if demo else 'não'}).")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    run()
