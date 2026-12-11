from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select
from pydantic import BaseModel, EmailStr

from app.database import get_db
from app.models.order import NewsletterSubscriber

router = APIRouter(prefix="/api", tags=["newsletter"])


class NewsletterIn(BaseModel):
    email: EmailStr


class ContactIn(BaseModel):
    name: str
    email: EmailStr
    message: str


@router.post("/newsletter", status_code=201)
def subscribe(body: NewsletterIn, db: Session = Depends(get_db)):
    existing = db.scalar(select(NewsletterSubscriber).where(NewsletterSubscriber.email == body.email))
    if existing:
        raise HTTPException(status_code=409, detail="E-mail já inscrito")
    db.add(NewsletterSubscriber(email=body.email))
    db.commit()
    return {"ok": True}


@router.post("/contact")
def contact(body: ContactIn):
    # Fase 4: salva/envia por e-mail — por ora apenas confirma recebimento
    return {"ok": True, "message": "Mensagem recebida. Entraremos em contato em breve."}
