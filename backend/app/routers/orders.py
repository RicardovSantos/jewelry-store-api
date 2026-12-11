from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime, timezone
from typing import Optional

from app.database import get_db
from app.models.order import Order, OrderItem
from app.models.product import Product
from app.models.coupon import Coupon
from app.models.user import User
from app.core.deps import current_user
from app.schemas.order import OrderIn, OrderOut, OrderCreatedOut
from app.core.order_access import optional_user as _optional_user, order_with_access
from app.core.security import create_order_token

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.post("", response_model=OrderCreatedOut, status_code=201)
def create_order(body: OrderIn, db: Session = Depends(get_db), user: Optional[User] = Depends(_optional_user)):
    # Resolver produtos e validar estoque
    order_items = []
    subtotal = 0.0
    for item_in in body.items:
        product = db.scalar(select(Product).where(Product.slug == item_in.slug, Product.is_active == True))  # noqa: E712
        if not product:
            raise HTTPException(status_code=404, detail=f"Produto '{item_in.slug}' não encontrado")
        if product.stock < item_in.qty:
            raise HTTPException(
                status_code=409,
                detail=f"Estoque insuficiente para '{product.name}' (disponível: {product.stock})",
            )
        unit_price = float(product.price)
        line_total = round(unit_price * item_in.qty, 2)
        subtotal += line_total
        order_items.append(OrderItem(
            product_id=product.id,
            product_name=product.name,
            unit_price=unit_price,
            quantity=item_in.qty,
            line_total=line_total,
        ))

    subtotal = round(subtotal, 2)

    # Aplicar cupom (se fornecido)
    discount_total = 0.0
    coupon_id = None
    if body.coupon_code:
        coupon = db.scalar(select(Coupon).where(Coupon.code == body.coupon_code, Coupon.is_active == True))  # noqa: E712
        if coupon:
            now = datetime.now(timezone.utc)
            valid = (
                (coupon.valid_to is None or coupon.valid_to.replace(tzinfo=timezone.utc) >= now)
                and (coupon.usage_limit is None or coupon.times_used < coupon.usage_limit)
                and float(coupon.min_order_total) <= subtotal
            )
            if valid:
                if coupon.discount_type == "percent":
                    discount_total = round(subtotal * float(coupon.discount_value) / 100, 2)
                else:
                    discount_total = min(round(float(coupon.discount_value), 2), subtotal)
                coupon_id = coupon.id
                coupon.times_used += 1

    total = round(subtotal - discount_total, 2)

    order = Order(
        user_id=user.id if user else None,
        customer_name=body.name,
        customer_email=body.email,
        customer_phone=body.phone,
        customer_cpf=body.cpf,
        shipping_cep=body.cep,
        shipping_street=body.street,
        shipping_number=body.number,
        shipping_complement=body.complement,
        shipping_neighborhood=body.neighborhood,
        shipping_city=body.city,
        shipping_state=body.state,
        subtotal=subtotal,
        discount_total=discount_total,
        shipping_cost=0.0,
        total=total,
        coupon_id=coupon_id,
        status="pending",
    )
    db.add(order)
    db.flush()

    for oi in order_items:
        oi.order_id = order.id
        db.add(oi)

    db.commit()
    db.refresh(order)
    out = OrderOut.model_validate(order).model_dump()
    return OrderCreatedOut(**out, order_token=create_order_token(order.id))


@router.get("", response_model=list[OrderOut])
def list_my_orders(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.scalars(select(Order).where(Order.user_id == user.id)).all()


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order: Order = Depends(order_with_access)):
    return order
