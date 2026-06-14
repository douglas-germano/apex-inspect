from __future__ import annotations

from fastapi import Request
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.models.user import User


def _client_ip(request: Request | None) -> str | None:
    if request is None:
        return None
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else None


def record_audit(
    db: Session,
    *,
    action: str,
    actor: User | None = None,
    actor_email: str | None = None,
    entity: str | None = None,
    entity_id: int | str | None = None,
    description: str | None = None,
    request: Request | None = None,
    commit: bool = True,
) -> AuditLog:
    """Registra uma operação de tratamento de dados pessoais (LGPD Art. 37)."""
    log = AuditLog(
        actor_user_id=actor.id if actor else None,
        actor_email=actor_email or (actor.email if actor else None),
        action=action,
        entity=entity,
        entity_id=str(entity_id) if entity_id is not None else None,
        description=description,
        ip_address=_client_ip(request),
    )
    db.add(log)
    if commit:
        db.commit()
    return log
