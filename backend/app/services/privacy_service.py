from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.errors import DomainError
from app.models.inspection import Inspection
from app.models.report import Report
from app.models.user import User
from app.services.audit_service import record_audit


class PrivacyService:
    """Atende aos direitos do titular previstos no Art. 18 da LGPD."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def export_user_data(self, user: User) -> dict[str, Any]:
        """Confirmação de tratamento + portabilidade (Art. 18, I, II e V)."""
        inspections = self.db.scalars(
            select(Inspection).where(
                (Inspection.inspector_id == user.id) | (Inspection.engineer_id == user.id)
            )
        ).all()

        return {
            "gerado_em": datetime.now(timezone.utc).isoformat(),
            "titular": {
                "id": user.id,
                "nome": user.name,
                "email": user.email,
                "perfil": user.role,
                "ativo": user.is_active,
                "empresa_id": user.company_id,
                "criado_em": user.created_at.isoformat() if user.created_at else None,
                "consentimento_em": user.consent_given_at.isoformat() if user.consent_given_at else None,
                "versao_politica_aceita": user.privacy_policy_version,
            },
            "finalidade_do_tratamento": (
                "Gestão de inspeções técnicas, emissão de laudos de conformidade "
                "normativa e controle de acesso ao sistema."
            ),
            "base_legal": "Execução de contrato e cumprimento de obrigação legal/regulatória (Art. 7, V e II).",
            "inspecoes_vinculadas": [
                {
                    "id": insp.id,
                    "tipo": insp.inspection_type,
                    "data": insp.inspection_date.isoformat() if insp.inspection_date else None,
                    "papel": "inspetor" if insp.inspector_id == user.id else "engenheiro",
                }
                for insp in inspections
            ],
            "encarregado_dpo": {"nome": settings.dpo_name, "email": settings.dpo_email},
        }

    def anonymize_user(self, user_id: int, actor: User, request=None) -> User:
        """Anonimização do titular (Art. 18, IV/VI e Art. 16).

        Preserva os registros de inspeções/laudos por obrigação legal de guarda,
        removendo os dados pessoais que tornam o titular identificável.
        """
        user = self.db.get(User, user_id)
        if not user:
            raise DomainError("Usuário não encontrado", 404)
        if user.anonymized_at:
            raise DomainError("Usuário já anonimizado", 400)

        report_count = self.db.scalar(
            select(Report).where(Report.issued_by_id == user.id).limit(1)
        )
        inspection_count = self.db.scalar(
            select(Inspection).where(
                (Inspection.inspector_id == user.id) | (Inspection.engineer_id == user.id)
            ).limit(1)
        )
        has_legal_records = bool(report_count or inspection_count)

        now = datetime.now(timezone.utc)
        placeholder = f"titular-anonimizado-{user.id}"
        user.name = "Titular anonimizado"
        user.email = f"{placeholder}@anonimizado.invalid"
        # Senha inutilizável — impede login após anonimização.
        user.hashed_password = "!anonimizado!"
        user.is_active = False
        user.consent_given_at = None
        user.privacy_policy_version = None
        user.anonymized_at = now

        record_audit(
            self.db,
            action="user.anonymized",
            actor=actor,
            entity="user",
            entity_id=user_id,
            description=(
                "Anonimização atendendo Art. 18 da LGPD."
                + (" Registros legais (laudos/inspeções) preservados sob Art. 16." if has_legal_records else "")
            ),
            request=request,
            commit=False,
        )
        self.db.commit()
        self.db.refresh(user)
        return user
