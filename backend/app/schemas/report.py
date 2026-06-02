from __future__ import annotations

from datetime import datetime

from app.models.enums import ReportStatus
from app.schemas.common import ORMModel


class ReportRead(ORMModel):
    id: int
    inspection_id: int
    report_number: str
    version: int
    html_content: str
    pdf_path: str | None = None
    document_hash: str | None = None
    issued_at: datetime | None = None
    issued_by_id: int | None = None
    status: ReportStatus
    created_at: datetime


class ReportGenerateRequest(ORMModel):
    inspection_id: int
