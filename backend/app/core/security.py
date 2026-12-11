from datetime import datetime, timedelta, timezone
from typing import Optional
import bcrypt
import jwt
from app.config import settings

# bcrypt só considera os 72 primeiros bytes; os schemas limitam a senha a 72.
_DUMMY_HASH = bcrypt.hashpw(b"dummy-password-for-timing", bcrypt.gensalt()).decode()


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


def verify_dummy(plain: str) -> None:
    """Gasta o mesmo tempo de uma verificação real (usuário inexistente)."""
    try:
        bcrypt.checkpw(plain.encode(), _DUMMY_HASH.encode())
    except ValueError:
        pass


def _encode(claims: dict, delta: timedelta) -> str:
    expire = datetime.now(timezone.utc) + delta
    return jwt.encode({**claims, "exp": expire}, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_access_token(subject: str, expires_delta: Optional[timedelta] = None) -> str:
    return _encode({"sub": subject, "type": "access"},
                   expires_delta or timedelta(minutes=settings.access_token_ttl_min))


def create_refresh_token(subject: str) -> str:
    return _encode({"sub": subject, "type": "refresh"}, timedelta(days=settings.refresh_token_ttl_days))


def create_order_token(order_id: int) -> str:
    """Capacidade de ler/pagar UM pedido (checkout de visitante)."""
    return _encode({"sub": str(order_id), "type": "order"}, timedelta(hours=settings.order_token_ttl_hours))


def decode_token(token: str, expected_type: Optional[str] = None) -> Optional[dict]:
    """Decodifica e, se expected_type for dado, exige esse tipo de token."""
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except jwt.PyJWTError:
        return None
    if expected_type is not None and payload.get("type") != expected_type:
        return None
    return payload
