from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String, Boolean, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import UserRole


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(Enum(UserRole), nullable=False, default=UserRole.tecnico)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    company_id: Mapped[int | None] = mapped_column(ForeignKey("companies.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # --- LGPD (Lei 13.709/2018) ---
    # Aceite da política de privacidade e versão vigente no momento do aceite (Art. 8/9).
    consent_given_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    privacy_policy_version: Mapped[str | None] = mapped_column(String(20))
    # Marca de anonimização — preenchida quando o titular exerce o direito de
    # eliminação (Art. 18 VI); o registro é mantido anonimizado para fins legais.
    anonymized_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    company = relationship("Company", back_populates="users")
    inspections_as_inspector = relationship("Inspection", foreign_keys="Inspection.inspector_id", back_populates="inspector")
    inspections_as_engineer = relationship("Inspection", foreign_keys="Inspection.engineer_id", back_populates="engineer")
