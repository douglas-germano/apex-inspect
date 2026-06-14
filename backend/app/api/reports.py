from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import ensure_company_scope, get_current_user
from app.db.session import get_db
from app.services.audit_service import record_audit
from app.models.enums import UserRole
from app.models.inspection import Inspection
from app.models.report import Report
from app.models.user import User
from app.schemas.report import ReportRead
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("", response_model=list[ReportRead])
def list_reports(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = select(Report).options(joinedload(Report.inspection)).order_by(Report.created_at.desc())
    if user.role == UserRole.cliente:
        query = query.join(Report.inspection).where(Inspection.company_id == user.company_id)
    return list(db.scalars(query))


@router.post("/generate/{inspection_id}", response_model=ReportRead)
def generate_report(inspection_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return ReportService(db).generate_for_inspection(inspection_id, user)


@router.get("/{report_id}", response_model=ReportRead)
def get_report(report_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    report = db.scalar(select(Report).where(Report.id == report_id).options(joinedload(Report.inspection)))
    if not report:
        raise HTTPException(status_code=404, detail="Laudo não encontrado")
    ensure_company_scope(user, report.inspection.company_id)
    return report


@router.get("/{report_id}/download")
def download_report(report_id: int, request: Request, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    report = db.scalar(select(Report).where(Report.id == report_id).options(joinedload(Report.inspection)))
    if not report or not report.pdf_path:
        raise HTTPException(status_code=404, detail="PDF não encontrado")
    ensure_company_scope(user, report.inspection.company_id)
    record_audit(
        db,
        action="report.download",
        actor=user,
        entity="report",
        entity_id=report.id,
        description=f"Download do laudo {report.report_number}",
        request=request,
    )
    path = Path(report.pdf_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="Arquivo não encontrado no armazenamento")
    return FileResponse(path, media_type="application/pdf", filename=f"{report.report_number}.pdf")
