from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256

from jinja2 import Environment, FileSystemLoader, select_autoescape
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload
from app.core.errors import DomainError
from app.models.enums import InspectionStatus, ReportStatus, UserRole
from app.models.inspection import Inspection
from app.models.checklist import InspectionChecklistAnswer
from app.models.report import Report
from app.models.user import User
from app.services.storage_service import StorageService


class ReportService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.storage = StorageService()
        self.templates = Environment(
            loader=FileSystemLoader("app/templates"),
            autoescape=select_autoescape(["html", "xml"]),
        )

    def generate_for_inspection(self, inspection_id: int, user: User) -> Report:
        if user.role not in (UserRole.admin, UserRole.engenheiro):
            raise DomainError("Apenas admin ou engenheiro pode finalizar laudo", 403)

        inspection = self.db.execute(
            select(Inspection)
            .where(Inspection.id == inspection_id)
            .options(
                joinedload(Inspection.company),
                joinedload(Inspection.equipment),
                joinedload(Inspection.inspector),
                joinedload(Inspection.engineer),
                joinedload(Inspection.checklist_answers).joinedload(InspectionChecklistAnswer.item),
            )
        ).unique().scalar_one_or_none()
        if not inspection:
            raise DomainError("Inspeção não encontrada", 404)
        if inspection.status != InspectionStatus.finalizado:
            raise DomainError("Finalize a inspeção antes de emitir o laudo", 400)

        latest_version = self.db.scalar(
            select(func.max(Report.version)).where(Report.inspection_id == inspection.id)
        ) or 0
        report_number = f"APX-{datetime.now().year}-{inspection.id:05d}-V{latest_version + 1}"
        template = self.templates.get_template("report.html")
        html = template.render(inspection=inspection, report_number=report_number, issued_by=user)
        from weasyprint import HTML

        pdf_bytes = HTML(string=html, base_url=".").write_pdf()
        document_hash = sha256(pdf_bytes).hexdigest()
        pdf_path = self.storage.save_bytes("reports", f"{report_number}.pdf", pdf_bytes)

        report = Report(
            inspection_id=inspection.id,
            report_number=report_number,
            version=latest_version + 1,
            html_content=html,
            pdf_path=pdf_path,
            document_hash=document_hash,
            issued_at=datetime.now(timezone.utc),
            issued_by_id=user.id,
            status=ReportStatus.emitido,
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report
