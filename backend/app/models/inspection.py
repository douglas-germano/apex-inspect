from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import Date, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import InspectionConclusion, InspectionStatus


class Inspection(Base):
    __tablename__ = "inspections"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    equipment_id: Mapped[int] = mapped_column(ForeignKey("equipment.id"), nullable=False, index=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("companies.id"), nullable=False, index=True)
    inspector_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    engineer_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    checklist_template_id: Mapped[int | None] = mapped_column(ForeignKey("checklist_templates.id"))
    inspection_type: Mapped[str] = mapped_column(String(120), nullable=False)
    inspection_date: Mapped[date] = mapped_column(Date, nullable=False)
    conclusion: Mapped[InspectionConclusion | None] = mapped_column(Enum(InspectionConclusion))
    technical_description: Mapped[str | None] = mapped_column(Text)
    non_conformities: Mapped[str | None] = mapped_column(Text)
    recommendations: Mapped[str | None] = mapped_column(Text)
    correction_deadline: Mapped[date | None] = mapped_column(Date)
    photos: Mapped[str | None] = mapped_column(Text)
    technical_signature_path: Mapped[str | None] = mapped_column(String(255))
    art_number: Mapped[str | None] = mapped_column(String(120))
    status: Mapped[InspectionStatus] = mapped_column(Enum(InspectionStatus), default=InspectionStatus.rascunho, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    equipment = relationship("Equipment", back_populates="inspections")
    company = relationship("Company", back_populates="inspections")
    inspector = relationship("User", foreign_keys=[inspector_id], back_populates="inspections_as_inspector")
    engineer = relationship("User", foreign_keys=[engineer_id], back_populates="inspections_as_engineer")
    checklist_template = relationship("ChecklistTemplate")
    checklist_answers = relationship("InspectionChecklistAnswer", back_populates="inspection", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="inspection")
