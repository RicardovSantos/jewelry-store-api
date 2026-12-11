from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel, EmailStr
from typing import Optional
from decimal import Decimal

from app.database import get_db
from app.models.product import Product, ProductImage
from app.models.category import Category
from app.models.collection import Collection
from app.models.coupon import Coupon
from app.models.order import Order, NewsletterSubscriber
from app.core.deps import require_admin
from app.schemas.product import ProductOut, ProductDetailOut, ProductListResponse
from app.schemas.category import CategoryOut, CollectionOut
import math

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ── Schemas de entrada ────────────────────────────────────────────────────────

class ProductIn(BaseModel):
    name: str
    slug: str
    description: str = ""
    price: float
    compare_at_price: Optional[float] = None
    sku: str
    stock: int = 0
    is_new: bool = False
    is_bestseller: bool = False
    is_waterproof: bool = False
    is_active: bool = True
    category_ids: list[int] = []
    collection_ids: list[int] = []


class CategoryIn(BaseModel):
    name: str
    slug: str
    display_order: int = 0
    image_url: str = ""
    parent_id: Optional[int] = None
    is_active: bool = True


class CollectionIn(BaseModel):
    name: str
    slug: str
    display_order: int = 0
    image_url: str = ""
    is_active: bool = True


class CouponIn(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    min_order_total: float = 0
    usage_limit: Optional[int] = None
    is_active: bool = True


class NewsletterOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    email: str


class OrderSummaryOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    status: str
    customer_name: str
    customer_email: str
    total: float

    @classmethod
    def model_validate(cls, obj, **kwargs):
        if hasattr(obj, "total") and isinstance(obj.total, Decimal):
            obj.total = float(obj.total)
        return super().model_validate(obj, **kwargs)


class CouponOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    code: str
    discount_type: str
    discount_value: float
    min_order_total: float
    usage_limit: Optional[int]
    times_used: int
    is_active: bool


# ── Produtos ──────────────────────────────────────────────────────────────────

@router.get("/products", response_model=ProductListResponse)
def admin_list_products(
    page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db), _=Depends(require_admin),
):
    stmt = select(Product)
    total = db.scalar(select(__import__("sqlalchemy").func.count()).select_from(stmt.subquery()))
    items = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()
    return ProductListResponse(
        items=items, total=total, page=page, page_size=page_size,
        total_pages=math.ceil(total / page_size) if total else 1,
    )


@router.post("/products", response_model=ProductDetailOut, status_code=201)
def admin_create_product(body: ProductIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    if db.scalar(select(Product).where(Product.slug == body.slug)):
        raise HTTPException(status_code=409, detail="Slug já existe")
    product = Product(
        name=body.name, slug=body.slug, description=body.description,
        price=body.price, compare_at_price=body.compare_at_price,
        sku=body.sku, stock=body.stock,
        is_new=body.is_new, is_bestseller=body.is_bestseller,
        is_waterproof=body.is_waterproof, is_active=body.is_active,
    )
    _set_relations(product, body, db)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/products/{slug}", response_model=ProductDetailOut)
def admin_update_product(slug: str, body: ProductIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    product = db.scalar(select(Product).where(Product.slug == slug))
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    for field in ("name", "slug", "description", "price", "compare_at_price",
                  "sku", "stock", "is_new", "is_bestseller", "is_waterproof", "is_active"):
        setattr(product, field, getattr(body, field))
    _set_relations(product, body, db)
    db.commit()
    db.refresh(product)
    return product


@router.patch("/products/{slug}/deactivate", response_model=ProductDetailOut)
def admin_deactivate_product(slug: str, db: Session = Depends(get_db), _=Depends(require_admin)):
    product = db.scalar(select(Product).where(Product.slug == slug))
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    product.is_active = False
    db.commit()
    db.refresh(product)
    return product


def _set_relations(product: Product, body: ProductIn, db: Session):
    if body.category_ids:
        cats = db.scalars(select(Category).where(Category.id.in_(body.category_ids))).all()
        product.categories = list(cats)
    if body.collection_ids:
        cols = db.scalars(select(Collection).where(Collection.id.in_(body.collection_ids))).all()
        product.collections = list(cols)


# ── Categorias ────────────────────────────────────────────────────────────────

@router.post("/categories", response_model=CategoryOut, status_code=201)
def admin_create_category(body: CategoryIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    cat = Category(**body.model_dump())
    db.add(cat)
    db.commit()
    db.refresh(cat)
    return cat


@router.put("/categories/{category_id}", response_model=CategoryOut)
def admin_update_category(category_id: int, body: CategoryIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    cat = db.scalar(select(Category).where(Category.id == category_id))
    if not cat:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    for k, v in body.model_dump().items():
        setattr(cat, k, v)
    db.commit()
    db.refresh(cat)
    return cat


# ── Coleções ─────────────────────────────────────────────────────────────────

@router.post("/collections", response_model=CollectionOut, status_code=201)
def admin_create_collection(body: CollectionIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    col = Collection(**body.model_dump())
    db.add(col)
    db.commit()
    db.refresh(col)
    return col


# ── Cupons ────────────────────────────────────────────────────────────────────

@router.post("/coupons", response_model=CouponOut, status_code=201)
def admin_create_coupon(body: CouponIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    if db.scalar(select(Coupon).where(Coupon.code == body.code)):
        raise HTTPException(status_code=409, detail="Código já existe")
    coupon = Coupon(**body.model_dump())
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon


@router.patch("/coupons/{code}/deactivate", response_model=CouponOut)
def admin_deactivate_coupon(code: str, db: Session = Depends(get_db), _=Depends(require_admin)):
    coupon = db.scalar(select(Coupon).where(Coupon.code == code))
    if not coupon:
        raise HTTPException(status_code=404, detail="Cupom não encontrado")
    coupon.is_active = False
    db.commit()
    db.refresh(coupon)
    return coupon


# ── Pedidos ───────────────────────────────────────────────────────────────────

@router.get("/orders", response_model=list[OrderSummaryOut])
def admin_list_orders(db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.scalars(select(Order).order_by(Order.created_at.desc())).all()


# ── Newsletter ────────────────────────────────────────────────────────────────

@router.get("/newsletter", response_model=list[NewsletterOut])
def admin_list_newsletter(db: Session = Depends(get_db), _=Depends(require_admin)):
    return db.scalars(select(NewsletterSubscriber).order_by(NewsletterSubscriber.created_at.desc())).all()
