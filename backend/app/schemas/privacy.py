from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel

from app.schemas.common import ORMModel


class ConsentRequest(BaseModel):
    policy_version: str


class PrivacyInfo(BaseModel):
    """Informações de transparência ao titular (LGPD Art. 9)."""

    controller: str
    dpo_name: str
    dpo_email: str
    privacy_policy_version: str
    purpose: str
    legal_basis: str
    retention_months: int
    rights: list[str]


class DataExport(BaseModel):
    gerado_em: str
    titular: dict[str, Any]
    finalidade_do_tratamento: str
    base_legal: str
    inspecoes_vinculadas: list[dict[str, Any]]
    encarregado_dpo: dict[str, str]


class AuditLogRead(ORMModel):
    id: int
    actor_user_id: int | None = None
    actor_email: str | None = None
    action: str
    entity: str | None = None
    entity_id: str | None = None
    description: str | None = None
    ip_address: str | None = None
    created_at: datetime
