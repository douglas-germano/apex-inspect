from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_roles
from app.core.config import settings
from app.db.session import get_db
from app.models.audit_log import AuditLog
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.privacy import AuditLogRead, ConsentRequest, DataExport, PrivacyInfo
from app.schemas.user import UserRead
from app.services.audit_service import record_audit
from app.services.privacy_service import PrivacyService

router = APIRouter(prefix="/privacy", tags=["privacy"])

TITULAR_RIGHTS = [
    "Confirmação da existência de tratamento (Art. 18, I)",
    "Acesso aos dados (Art. 18, II)",
    "Correção de dados incompletos, inexatos ou desatualizados (Art. 18, III)",
    "Anonimização, bloqueio ou eliminação de dados desnecessários (Art. 18, IV)",
    "Portabilidade dos dados (Art. 18, V)",
    "Eliminação dos dados tratados com consentimento (Art. 18, VI)",
    "Informação sobre compartilhamento (Art. 18, VII)",
    "Revogação do consentimento (Art. 18, IX)",
]


@router.get("/info", response_model=PrivacyInfo)
def privacy_info() -> PrivacyInfo:
    """Informações de transparência ao titular (Art. 9). Endpoint público."""
    return PrivacyInfo(
        controller="Apex Engenharia",
        dpo_name=settings.dpo_name,
        dpo_email=settings.dpo_email,
        privacy_policy_version=settings.privacy_policy_version,
        purpose=(
            "Gestão de inspeções técnicas, emissão de laudos de conformidade normativa "
            "e controle de acesso ao sistema."
        ),
        legal_basis="Execução de contrato e cumprimento de obrigação legal/regulatória (Art. 7, II e V).",
        retention_months=settings.data_retention_months,
        rights=TITULAR_RIGHTS,
    )


@router.post("/consent", response_model=UserRead)
def give_consent(
    payload: ConsentRequest,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Registra o aceite da política de privacidade pelo titular (Art. 8)."""
    user.consent_given_at = datetime.now(timezone.utc)
    user.privacy_policy_version = payload.policy_version
    record_audit(
        db,
        action="privacy.consent",
        actor=user,
        entity="user",
        entity_id=user.id,
        description=f"Aceite da política de privacidade v{payload.policy_version}",
        request=request,
        commit=False,
    )
    db.commit()
    db.refresh(user)
    return user


@router.get("/me/export", response_model=DataExport)
def export_my_data(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    """Direito de acesso e portabilidade (Art. 18, II e V)."""
    data = PrivacyService(db).export_user_data(user)
    record_audit(
        db,
        action="privacy.export",
        actor=user,
        entity="user",
        entity_id=user.id,
        description="Exportação dos próprios dados pessoais (portabilidade)",
        request=request,
    )
    return data


@router.post("/users/{user_id}/anonymize", response_model=UserRead)
def anonymize_user(
    user_id: int,
    request: Request,
    db: Session = Depends(get_db),
    actor: User = Depends(require_roles(UserRole.admin)),
):
    """Eliminação/anonimização do titular (Art. 18, IV/VI). Restrito ao admin."""
    return PrivacyService(db).anonymize_user(user_id, actor, request=request)


@router.get("/audit-logs", response_model=list[AuditLogRead])
def list_audit_logs(
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.admin)),
    limit: int = 200,
):
    """Registro das operações de tratamento (Art. 37). Restrito ao admin."""
    query = select(AuditLog).order_by(AuditLog.created_at.desc()).limit(min(limit, 1000))
    return list(db.scalars(query))
