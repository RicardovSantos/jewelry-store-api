from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from typing import Optional
import math

from app.database import get_db
from app.models.product import Product
from app.models.category import Category
from app.models.collection import Collection
from app.schemas.product import ProductOut, ProductDetailOut, ProductListResponse

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=ProductListResponse)
def list_products(
    category:   Optional[str] = Query(None),
    collection: Optional[str] = Query(None),
    waterproof: Optional[bool] = Query(None),
    q:          Optional[str] = Query(None),
    sort:       Optional[str] = Query(None),
    page:       int = Query(1, ge=1),
    page_size:  int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    stmt = select(Product).where(Product.is_active == True)  # noqa: E712

    if category:
        stmt = stmt.join(Product.categories).where(Category.slug == category)
    if collection:
        stmt = stmt.join(Product.collections).where(Collection.slug == collection)
    if waterproof:
        stmt = stmt.where(Product.is_waterproof == True)  # noqa: E712
    if q:
        stmt = stmt.where(Product.name.ilike(f"%{q}%"))

    if sort == "price_asc":
        stmt = stmt.order_by(Product.price.asc())
    elif sort == "price_desc":
        stmt = stmt.order_by(Product.price.desc())
    elif sort == "newest":
        stmt = stmt.order_by(Product.created_at.desc())
    else:
        stmt = stmt.order_by(Product.created_at.desc())

    total = db.scalar(select(func.count()).select_from(stmt.subquery()))
    items = db.scalars(stmt.offset((page - 1) * page_size).limit(page_size)).all()

    return ProductListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total else 1,
    )


@router.get("/{slug}", response_model=ProductDetailOut)
def get_product(slug: str, db: Session = Depends(get_db)):
    product = db.scalar(select(Product).where(Product.slug == slug, Product.is_active == True))  # noqa: E712
    if not product:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    return product
