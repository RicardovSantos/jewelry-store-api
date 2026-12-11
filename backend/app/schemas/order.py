from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from decimal import Decimal


class OrderItemIn(BaseModel):
    slug: str = Field(max_length=200)
    qty: int = Field(ge=1, le=50)


class OrderIn(BaseModel):
    # cliente
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    phone: str = Field(default="", max_length=20)
    cpf: str = Field(default="", max_length=14)
    # endereço de entrega
    cep: str = Field(max_length=9)
    street: str = Field(max_length=200)
    number: str = Field(max_length=20)
    complement: str = Field(default="", max_length=100)
    neighborhood: str = Field(max_length=100)
    city: str = Field(max_length=100)
    state: str = Field(max_length=2)
    # itens e cupom
    items: list[OrderItemIn] = Field(min_length=1, max_length=50)
    coupon_code: Optional[str] = Field(default=None, max_length=50)


class OrderItemOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    product_name: str
    unit_price: float
    quantity: int
    line_total: float


class OrderOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    status: str
    customer_name: str
    customer_email: str
    subtotal: float
    discount_total: float
    shipping_cost: float
    total: float
    items: list[OrderItemOut] = []

    @classmethod
    def model_validate(cls, obj, **kwargs):
        if hasattr(obj, "subtotal") and isinstance(obj.subtotal, Decimal):
            obj.subtotal = float(obj.subtotal)
        if hasattr(obj, "total") and isinstance(obj.total, Decimal):
            obj.total = float(obj.total)
        if hasattr(obj, "discount_total") and isinstance(obj.discount_total, Decimal):
            obj.discount_total = float(obj.discount_total)
        if hasattr(obj, "shipping_cost") and isinstance(obj.shipping_cost, Decimal):
            obj.shipping_cost = float(obj.shipping_cost)
        return super().model_validate(obj, **kwargs)


class OrderCreatedOut(OrderOut):
    # Capacidade para consultar/pagar este pedido (checkout de visitante).
    order_token: str
