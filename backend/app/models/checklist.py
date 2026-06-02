from __future__ import annotations

from datetime import datetime

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import ChecklistAnswerStatus, EquipmentType


class ChecklistTemplate(Base):
    __tablename__ = "checklist_templates"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(180), nullable=False, unique=True)
    equipment_type: Mapped[EquipmentType | None] = mapped_column(Enum(EquipmentType))
    standard: Mapped[str | None] = mapped_column(String(80))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    items = relationship("ChecklistItem", back_populates="template", cascade="all, delete-orphan", order_by="ChecklistItem.position")


class ChecklistItem(Base):
    __tablename__ = "checklist_items"

    id: Mapped[int] = mapped_column(primary_key=True)
    template_id: Mapped[int] = mapped_column(ForeignKey("checklist_templates.id"), nullable=False, index=True)
    position: Mapped[int] = mapped_column(Integer, default=0)
    section: Mapped[str | None] = mapped_column(String(120))
    requirement: Mapped[str] = mapped_column(Text, nullable=False)
    reference: Mapped[str | None] = mapped_column(String(120))
    is_required: Mapped[bool] = mapped_column(Boolean, default=True)

    template = relationship("ChecklistTemplate", back_populates="items")
    answers = relationship("InspectionChecklistAnswer", back_populates="item")


class InspectionChecklistAnswer(Base):
    __tablename__ = "inspection_checklist_answers"

    id: Mapped[int] = mapped_column(primary_key=True)
    inspection_id: Mapped[int] = mapped_column(ForeignKey("inspections.id"), nullable=False, index=True)
    checklist_item_id: Mapped[int] = mapped_column(ForeignKey("checklist_items.id"), nullable=False)
    answer: Mapped[ChecklistAnswerStatus] = mapped_column(Enum(ChecklistAnswerStatus), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text)
    evidence_path: Mapped[str | None] = mapped_column(String(255))

    inspection = relationship("Inspection", back_populates="checklist_answers")
    item = relationship("ChecklistItem", back_populates="answers")
