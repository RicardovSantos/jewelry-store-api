from pydantic import BaseModel
from typing import Optional


class AddressIn(BaseModel):
    cep: str
    street: str
    number: str
    complement: str = ""
    neighborhood: str
    city: str
    state: str
    is_default: bool = False


class AddressOut(BaseModel):
    model_config = {"from_attributes": True}
    id: int
    cep: str
    street: str
    number: str
    complement: str
    neighborhood: str
    city: str
    state: str
    is_default: bool
