from __future__ import annotations

from functools import lru_cache

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

INSECURE_SECRET = "change-me-in-production"


class Settings(BaseSettings):
    environment: str = "development"
    database_url: str = "postgresql+psycopg://apex:apex@localhost:5432/apex_inspect"
    secret_key: str = INSECURE_SECRET
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 720
    storage_backend: str = "local"
    local_storage_path: str = "app/uploads"
    public_api_url: str = "http://localhost:8000"

    # CORS — comma-separated list of allowed origins for the frontend.
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"

    # --- LGPD (Lei 13.709/2018) ---
    # Encarregado pelo Tratamento de Dados Pessoais (DPO) — Art. 41.
    dpo_name: str = "Encarregado de Dados - Apex Engenharia"
    dpo_email: str = "privacidade@apexengenharia.com.br"
    # Versão vigente da política de privacidade apresentada ao titular (Art. 9).
    privacy_policy_version: str = "1.0"
    # Prazo de retenção de dados pessoais após inatividade, em meses (Art. 15/16).
    # Laudos técnicos têm guarda legal própria; este prazo refere-se a dados
    # cadastrais que podem ser anonimizados decorrido o período.
    data_retention_months: int = 60

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def is_production(self) -> bool:
        return self.environment.lower() in {"production", "prod", "producao", "produção"}

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @field_validator("secret_key")
    @classmethod
    def _validate_secret_key(cls, value: str, info) -> str:
        environment = (info.data.get("environment") or "development").lower()
        is_prod = environment in {"production", "prod", "producao", "produção"}
        if is_prod and (value == INSECURE_SECRET or len(value) < 32):
            raise ValueError(
                "SECRET_KEY inseguro em produção: defina um valor único e aleatório com "
                "pelo menos 32 caracteres (LGPD Art. 46 — segurança da informação)."
            )
        return value


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
