from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import DomainError
from app.models.equipment import Equipment
from app.models.enums import InspectionStatus, UserRole
from app.models.inspection import Inspection
from app.models.user import User
from app.services.equipment_service import calculate_equipment_status, calculate_next_inspection


class InspectionService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def finalize(self, inspection: Inspection, user: User) -> Inspection:
        if user.role not in (UserRole.admin, UserRole.engenheiro):
            raise DomainError("Apenas admin ou engenheiro pode finalizar inspeção", 403)
        if inspection.status == InspectionStatus.cancelado:
            raise DomainError("Inspeção cancelada não pode ser finalizada", 400)
        equipment = self.db.get(Equipment, inspection.equipment_id)
        if not equipment:
            raise DomainError("Equipamento não encontrado", 404)

        inspection.status = InspectionStatus.finalizado
        equipment.last_inspection_date = inspection.inspection_date
        equipment.next_inspection_date = calculate_next_inspection(
            inspection.inspection_date, equipment.inspection_periodicity_months
        )
        equipment.status = calculate_equipment_status(equipment.next_inspection_date, equipment.status)
        self.db.commit()
        self.db.refresh(inspection)
        return inspection
