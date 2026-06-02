from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import can_write, ensure_company_scope, get_current_user
from app.db.session import get_db
from app.models.equipment import Equipment
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.equipment import EquipmentCreate, EquipmentRead, EquipmentUpdate
from app.services.equipment_service import calculate_equipment_status, calculate_next_inspection

router = APIRouter(prefix="/equipment", tags=["equipment"])


def serialize_equipment(item: Equipment) -> EquipmentRead:
    data = EquipmentRead.model_validate(item).model_dump()
    data["company_name"] = item.company.legal_name if item.company else None
    return EquipmentRead(**data)


@router.get("", response_model=list[EquipmentRead])
def list_equipment(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = select(Equipment).options(joinedload(Equipment.company)).order_by(Equipment.next_inspection_date.asc())
    if user.role == UserRole.cliente:
        query = query.where(Equipment.company_id == user.company_id)
    items = list(db.scalars(query))
    for item in items:
        item.status = calculate_equipment_status(item.next_inspection_date, item.status)
    db.commit()
    return [serialize_equipment(item) for item in items]


@router.post("", response_model=EquipmentRead)
def create_equipment(payload: EquipmentCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    can_write(user)
    item = Equipment(**payload.model_dump())
    if not item.next_inspection_date:
        item.next_inspection_date = calculate_next_inspection(item.last_inspection_date, item.inspection_periodicity_months)
    item.status = calculate_equipment_status(item.next_inspection_date, item.status)
    db.add(item)
    db.commit()
    db.refresh(item)
    item = db.scalar(select(Equipment).where(Equipment.id == item.id).options(joinedload(Equipment.company)))
    return serialize_equipment(item)


@router.get("/{equipment_id}", response_model=EquipmentRead)
def get_equipment(equipment_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(select(Equipment).where(Equipment.id == equipment_id).options(joinedload(Equipment.company)))
    if not item:
        raise HTTPException(status_code=404, detail="Equipamento não encontrado")
    ensure_company_scope(user, item.company_id)
    return serialize_equipment(item)


@router.patch("/{equipment_id}", response_model=EquipmentRead)
def update_equipment(equipment_id: int, payload: EquipmentUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    can_write(user)
    item = db.get(Equipment, equipment_id)
    if not item:
        raise HTTPException(status_code=404, detail="Equipamento não encontrado")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(item, field, value)
    if not item.next_inspection_date:
        item.next_inspection_date = calculate_next_inspection(item.last_inspection_date, item.inspection_periodicity_months)
    item.status = calculate_equipment_status(item.next_inspection_date, item.status)
    db.commit()
    item = db.scalar(select(Equipment).where(Equipment.id == equipment_id).options(joinedload(Equipment.company)))
    return serialize_equipment(item)
