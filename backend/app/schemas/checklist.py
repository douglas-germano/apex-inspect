from __future__ import annotations

from app.models.enums import ChecklistAnswerStatus, EquipmentType
from app.schemas.common import ORMModel


class ChecklistItemCreate(ORMModel):
    position: int = 0
    section: str | None = None
    requirement: str
    reference: str | None = None
    is_required: bool = True


class ChecklistItemRead(ChecklistItemCreate):
    id: int
    template_id: int


class ChecklistTemplateCreate(ORMModel):
    name: str
    equipment_type: EquipmentType | None = None
    standard: str | None = None
    is_active: bool = True
    items: list[ChecklistItemCreate] = []


class ChecklistTemplateRead(ORMModel):
    id: int
    name: str
    equipment_type: EquipmentType | None = None
    standard: str | None = None
    is_active: bool
    items: list[ChecklistItemRead] = []


class ChecklistAnswerCreate(ORMModel):
    checklist_item_id: int
    answer: ChecklistAnswerStatus
    notes: str | None = None
    evidence_path: str | None = None


class ChecklistAnswerRead(ChecklistAnswerCreate):
    id: int
    inspection_id: int
