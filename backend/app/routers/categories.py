from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.category import Category
from app.models.collection import Collection
from app.schemas.category import CategoryOut, CollectionOut

router = APIRouter(prefix="/api", tags=["catalog"])


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(
        select(Category).where(Category.is_active == True).order_by(Category.display_order)  # noqa: E712
    ).all()


@router.get("/collections", response_model=list[CollectionOut])
def list_collections(db: Session = Depends(get_db)):
    return db.scalars(
        select(Collection).where(Collection.is_active == True).order_by(Collection.display_order)  # noqa: E712
    ).all()
