from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.database import get_db
from app.models.address import Address
from app.models.user import User
from app.core.deps import current_user
from app.schemas.address import AddressIn, AddressOut

router = APIRouter(prefix="/api/addresses", tags=["addresses"])


@router.post("", response_model=AddressOut, status_code=201)
def create_address(body: AddressIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    addr = Address(**body.model_dump(), user_id=user.id)
    db.add(addr)
    db.commit()
    db.refresh(addr)
    return addr


@router.get("", response_model=list[AddressOut])
def list_addresses(db: Session = Depends(get_db), user: User = Depends(current_user)):
    return db.scalars(select(Address).where(Address.user_id == user.id)).all()


@router.get("/{address_id}", response_model=AddressOut)
def get_address(address_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    addr = db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not addr:
        raise HTTPException(status_code=404, detail="Endereço não encontrado")
    return addr


@router.put("/{address_id}", response_model=AddressOut)
def update_address(address_id: int, body: AddressIn, db: Session = Depends(get_db), user: User = Depends(current_user)):
    addr = db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not addr:
        raise HTTPException(status_code=404, detail="Endereço não encontrado")
    for k, v in body.model_dump().items():
        setattr(addr, k, v)
    db.commit()
    db.refresh(addr)
    return addr


@router.delete("/{address_id}", status_code=204)
def delete_address(address_id: int, db: Session = Depends(get_db), user: User = Depends(current_user)):
    addr = db.scalar(select(Address).where(Address.id == address_id, Address.user_id == user.id))
    if not addr:
        raise HTTPException(status_code=404, detail="Endereço não encontrado")
    db.delete(addr)
    db.commit()
