from pydantic import BaseModel, field_validator
from typing import Optional
from decimal import Decimal


class CategoryRef(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    slug: str


class CollectionRef(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    slug: str


class ProductImageOut(BaseModel):
    model_config = {"from_attributes": True}
    url: str
    alt: str
    display_order: int


class ProductOut(BaseModel):
    """Card de produto (listagem)."""
    model_config = {"from_attributes": True}

    id: int
    name: str
    slug: str
    price: float
    compare_at_price: Optional[float] = None
    stock: int
    is_new: bool
    is_bestseller: bool
    is_waterproof: bool
    images: list[ProductImageOut] = []
    categories: list[CategoryRef] = []
    collections: list[CollectionRef] = []

    @field_validator("price", "compare_at_price", mode="before")
    @classmethod
    def decimal_to_float(cls, v):
        return float(v) if isinstance(v, Decimal) else v


class ProductDetailOut(ProductOut):
    """Detalhe completo do produto."""
    description: str
    sku: str
    is_active: bool


class ProductListResponse(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    page_size: int
    total_pages: int
