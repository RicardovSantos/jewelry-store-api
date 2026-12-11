from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Sem valor padrão de propósito: a API não inicia sem estas variáveis.
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_ttl_min: int = 30
    refresh_token_ttl_days: int = 7
    order_token_ttl_hours: int = 24
    mp_access_token: str = ""
    # Segredo do webhook (painel do Mercado Pago). Vazio = webhook recusado (fail closed).
    mp_webhook_secret: str = ""
    frontend_url: str = "http://localhost:8080"

    @field_validator("jwt_secret")
    @classmethod
    def _segredo_forte(cls, v: str) -> str:
        if len(v) < 32:
            raise ValueError("JWT_SECRET precisa ter no mínimo 32 caracteres")
        return v


settings = Settings()
