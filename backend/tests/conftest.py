import os
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["JWT_SECRET"] = "chave-de-teste-com-no-minimo-32-caracteres-xxxx"
os.environ["MP_WEBHOOK_SECRET"] = "segredo-de-webhook-de-teste"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app as fastapi_app
from app.database import Base, get_db
import app.models  # noqa: F401 — registra todos os modelos em Base.metadata
from app.models.category import Category
from app.models.collection import Collection
from app.models.product import Product, ProductImage

# StaticPool garante que todas as conexões compartilham o mesmo banco em memória
engine_test = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
SessionTest = sessionmaker(autocommit=False, autoflush=False, bind=engine_test, expire_on_commit=False)


def override_get_db():
    db = SessionTest()
    try:
        yield db
    finally:
        db.close()


fastapi_app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_db():
    from app.core.ratelimit import login_limiter
    login_limiter.reset()
    Base.metadata.create_all(engine_test)
    yield
    Base.metadata.drop_all(engine_test)


@pytest.fixture
def client():
    return TestClient(fastapi_app)


@pytest.fixture
def seed_db():
    db = SessionTest()
    cat_col  = Category(name="Colares",   slug="colares",   display_order=1)
    cat_brin = Category(name="Brincos",   slug="brincos",   display_order=2)
    coll_lan = Collection(name="Lancamentos",  slug="lancamentos",   display_order=1)
    coll_mv  = Collection(name="Mais Vendidos", slug="mais-vendidos", display_order=2)
    db.add_all([cat_col, cat_brin, coll_lan, coll_mv])
    db.flush()

    p1 = Product(name="Choker Ouro", slug="choker-ouro", price=34.90, sku="SKU-001",
                 stock=10, is_new=True, is_active=True)
    p2 = Product(name="Brinco Esfera", slug="brinco-esfera", price=29.90, sku="SKU-002",
                 stock=5, is_bestseller=True, is_active=True)
    p3 = Product(name="Colar Esgotado", slug="colar-esgotado", price=49.90, sku="SKU-003",
                 stock=0, is_active=True)
    db.add_all([p1, p2, p3])
    db.flush()

    # M2N via append (após flush os IDs existem)
    p1.categories.append(cat_col)
    p1.collections.append(coll_lan)
    p1.images.append(ProductImage(url="/img/p1.jpg", alt="Choker Ouro", display_order=0))

    p2.categories.append(cat_brin)
    p2.collections.append(coll_mv)

    p3.categories.append(cat_col)
    p3.collections.append(coll_lan)

    db.commit()
    db.close()
    return {"products": [p1, p2, p3], "categories": [cat_col, cat_brin],
            "collections": [coll_lan, coll_mv]}
