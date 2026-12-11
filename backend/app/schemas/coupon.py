from pydantic import BaseModel
from typing import Optional


class CouponValidateIn(BaseModel):
    code: str
    order_total: float


class CouponValidateOut(BaseModel):
    code: str
    discount_type: str
    discount_value: float
    discount: float
    final_total: float
