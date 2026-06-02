from __future__ import annotations

from datetime import date, datetime

from app.models.enums import InspectionConclusion, InspectionStatus
from app.schemas.checklist import ChecklistAnswerCreate, ChecklistAnswerRead
from app.schemas.common import ORMModel


class InspectionBase(ORMModel):
    equipment_id: int
    company_id: int
    inspector_id: int
    engineer_id: int | None = None
    checklist_template_id: int | None = None
    inspection_type: str
    inspection_date: date
    conclusion: InspectionConclusion | None = None
    technical_description: str | None = None
    non_conformities: str | None = None
    recommendations: str | None = None
    correction_deadline: date | None = None
    photos: str | None = None
    technical_signature_path: str | None = None
    art_number: str | None = None
    status: InspectionStatus = InspectionStatus.rascunho


class InspectionCreate(InspectionBase):
    checklist_answers: list[ChecklistAnswerCreate] = []


class InspectionUpdate(ORMModel):
    equipment_id: int | None = None
    company_id: int | None = None
    inspector_id: int | None = None
    engineer_id: int | None = None
    checklist_template_id: int | None = None
    inspection_type: str | None = None
    inspection_date: date | None = None
    conclusion: InspectionConclusion | None = None
    technical_description: str | None = None
    non_conformities: str | None = None
    recommendations: str | None = None
    correction_deadline: date | None = None
    photos: str | None = None
    technical_signature_path: str | None = None
    art_number: str | None = None
    status: InspectionStatus | None = None
    checklist_answers: list[ChecklistAnswerCreate] | None = None


class InspectionRead(InspectionBase):
    id: int
    company_name: str | None = None
    equipment_name: str | None = None
    inspector_name: str | None = None
    engineer_name: str | None = None
    checklist_answers: list[ChecklistAnswerRead] = []
    created_at: datetime
