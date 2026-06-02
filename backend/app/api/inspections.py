from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload, selectinload

from app.api.deps import can_write, ensure_company_scope, get_current_user
from app.db.session import get_db
from app.models.checklist import InspectionChecklistAnswer
from app.models.enums import UserRole
from app.models.inspection import Inspection
from app.models.user import User
from app.schemas.inspection import InspectionCreate, InspectionRead, InspectionUpdate
from app.services.inspection_service import InspectionService

router = APIRouter(prefix="/inspections", tags=["inspections"])


def inspection_query():
    return select(Inspection).options(
        joinedload(Inspection.company),
        joinedload(Inspection.equipment),
        joinedload(Inspection.inspector),
        joinedload(Inspection.engineer),
        selectinload(Inspection.checklist_answers),
    )


def serialize_inspection(item: Inspection) -> InspectionRead:
    data = InspectionRead.model_validate(item).model_dump()
    data["company_name"] = item.company.legal_name if item.company else None
    data["equipment_name"] = item.equipment.name if item.equipment else None
    data["inspector_name"] = item.inspector.name if item.inspector else None
    data["engineer_name"] = item.engineer.name if item.engineer else None
    return InspectionRead(**data)


@router.get("", response_model=list[InspectionRead])
def list_inspections(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    query = inspection_query().order_by(Inspection.inspection_date.desc())
    if user.role == UserRole.cliente:
        query = query.where(Inspection.company_id == user.company_id)
    return [serialize_inspection(item) for item in db.scalars(query).unique()]


@router.post("", response_model=InspectionRead)
def create_inspection(payload: InspectionCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    can_write(user)
    data = payload.model_dump(exclude={"checklist_answers"})
    if user.role == UserRole.tecnico:
        data["inspector_id"] = user.id
    inspection = Inspection(**data)
    inspection.checklist_answers = [
        InspectionChecklistAnswer(**answer.model_dump()) for answer in payload.checklist_answers
    ]
    db.add(inspection)
    db.commit()
    item = db.scalar(inspection_query().where(Inspection.id == inspection.id))
    return serialize_inspection(item)


@router.get("/{inspection_id}", response_model=InspectionRead)
def get_inspection(inspection_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.scalar(inspection_query().where(Inspection.id == inspection_id))
    if not item:
        raise HTTPException(status_code=404, detail="Inspeção não encontrada")
    ensure_company_scope(user, item.company_id)
    return serialize_inspection(item)


@router.patch("/{inspection_id}", response_model=InspectionRead)
def update_inspection(inspection_id: int, payload: InspectionUpdate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    can_write(user)
    item = db.get(Inspection, inspection_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inspeção não encontrada")
    if item.status.value == "finalizado":
        raise HTTPException(status_code=400, detail="Inspeção finalizada deve ser versionada, não editada")
    data = payload.model_dump(exclude_unset=True, exclude={"checklist_answers"})
    for field, value in data.items():
        setattr(item, field, value)
    if payload.checklist_answers is not None:
        item.checklist_answers.clear()
        item.checklist_answers = [
            InspectionChecklistAnswer(**answer.model_dump()) for answer in payload.checklist_answers
        ]
    db.commit()
    item = db.scalar(inspection_query().where(Inspection.id == inspection_id))
    return serialize_inspection(item)


@router.post("/{inspection_id}/finalize", response_model=InspectionRead)
def finalize_inspection(inspection_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    item = db.get(Inspection, inspection_id)
    if not item:
        raise HTTPException(status_code=404, detail="Inspeção não encontrada")
    InspectionService(db).finalize(item, user)
    item = db.scalar(inspection_query().where(Inspection.id == inspection_id))
    return serialize_inspection(item)
