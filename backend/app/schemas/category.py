from pydantic import BaseModel
from typing import Optional


class CategoryOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    slug: str
    display_order: int
    image_url: str
    parent_id: Optional[int] = None


class CollectionOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    name: str
    slug: str
    display_order: int
    image_url: str
