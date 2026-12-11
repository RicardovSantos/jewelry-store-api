from typing import Optional

from fastapi import Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.database import get_db
from app.models.order import Order
from app.models.user import User

_bearer = HTTPBearer(auto_error=False)


def optional_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
    db: Session = Depends(get_db),
) -> Optional[User]:
    if not credentials:
        return None
    payload = decode_token(credentials.credentials, expected_type="access")
    if not payload:
        return None
    return db.scalar(select(User).where(User.id == int(payload["sub"]), User.is_active == True))  # noqa: E712


def order_with_access(
    order_id: int,
    db: Session = Depends(get_db),
    user: Optional[User] = Depends(optional_user),
    x_order_token: Optional[str] = Header(default=None),
) -> Order:
    """Pedido só para quem tem o token daquele pedido, o dono logado ou um admin.

    Qualquer falha devolve 404 (não revela se o id existe).
    """
    order = db.scalar(select(Order).where(Order.id == order_id))
    permitido = False
    if order is not None:
        if x_order_token:
            payload = decode_token(x_order_token, expected_type="order")
            permitido = bool(payload) and payload.get("sub") == str(order.id)
        if not permitido and user is not None:
            permitido = user.is_admin or (order.user_id is not None and order.user_id == user.id)
    if not permitido:
        raise HTTPException(status_code=404, detail="Pedido não encontrado")
    return order
