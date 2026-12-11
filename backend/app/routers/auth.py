from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.user import User
from app.core.security import hash_password, verify_password, verify_dummy, create_access_token, create_refresh_token, decode_token
from app.core.ratelimit import login_limiter
from app.core.deps import current_user
from app.schemas.auth import RegisterIn, LoginIn, TokenOut, AccessTokenOut, RefreshIn, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=201)
def register(body: RegisterIn, db: Session = Depends(get_db)):
    existing = db.scalar(select(User).where(User.email == body.email))
    if existing:
        raise HTTPException(status_code=409, detail="E-mail já cadastrado")
    user = User(name=body.name, email=body.email, password_hash=hash_password(body.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, request: Request, db: Session = Depends(get_db)):
    chave = f"{request.client.host if request.client else '?'}|{body.email.lower()}"
    if login_limiter.bloqueado(chave):
        raise HTTPException(status_code=429, detail="Muitas tentativas. Tente novamente em alguns minutos.")
    user = db.scalar(select(User).where(User.email == body.email, User.is_active == True))  # noqa: E712
    if not user:
        verify_dummy(body.password)
    if not user or not verify_password(body.password, user.password_hash):
        login_limiter.registrar_falha(chave)
        raise HTTPException(status_code=401, detail="Credenciais inválidas")
    login_limiter.limpar(chave)
    return TokenOut(
        access_token=create_access_token(str(user.id)),
        refresh_token=create_refresh_token(str(user.id)),
    )


@router.post("/refresh", response_model=AccessTokenOut)
def refresh(body: RefreshIn, db: Session = Depends(get_db)):
    payload = decode_token(body.refresh_token, expected_type="refresh")
    if not payload:
        raise HTTPException(status_code=401, detail="Refresh token inválido")
    user = db.scalar(select(User).where(User.id == int(payload["sub"]), User.is_active == True))  # noqa: E712
    if not user:
        raise HTTPException(status_code=401, detail="Usuário não encontrado")
    return AccessTokenOut(access_token=create_access_token(str(user.id)))


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return user
