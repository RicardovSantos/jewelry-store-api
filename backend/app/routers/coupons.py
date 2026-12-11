from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from datetime import datetime, timezone

from app.database import get_db
from app.models.coupon import Coupon
from app.schemas.coupon import CouponValidateIn, CouponValidateOut

router = APIRouter(prefix="/api/coupons", tags=["coupons"])


@router.post("/validate", response_model=CouponValidateOut)
def validate_coupon(body: CouponValidateIn, db: Session = Depends(get_db)):
    coupon = db.scalar(select(Coupon).where(Coupon.code == body.code))
    if not coupon:
        raise HTTPException(status_code=404, detail="Cupom não encontrado")

    now = datetime.now(timezone.utc)

    if not coupon.is_active:
        raise HTTPException(status_code=422, detail="Cupom inativo")
    if coupon.valid_to and coupon.valid_to.replace(tzinfo=timezone.utc) < now:
        raise HTTPException(status_code=422, detail="Cupom expirado")
    if coupon.usage_limit is not None and coupon.times_used >= coupon.usage_limit:
        raise HTTPException(status_code=422, detail="Cupom esgotado")
    if float(coupon.min_order_total) > body.order_total:
        raise HTTPException(
            status_code=422,
            detail=f"Pedido mínimo para este cupom: R$ {coupon.min_order_total:.2f}",
        )

    if coupon.discount_type == "percent":
        discount = body.order_total * float(coupon.discount_value) / 100
    else:
        discount = float(coupon.discount_value)

    discount = min(discount, body.order_total)
    final_total = round(body.order_total - discount, 2)

    return CouponValidateOut(
        code=coupon.code,
        discount_type=coupon.discount_type,
        discount_value=float(coupon.discount_value),
        discount=round(discount, 2),
        final_total=final_total,
    )
