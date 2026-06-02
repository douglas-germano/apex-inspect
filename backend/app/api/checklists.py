from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import can_write, get_current_user
from app.db.session import get_db
from app.models.checklist import ChecklistItem, ChecklistTemplate
from app.models.user import User
from app.schemas.checklist import ChecklistTemplateCreate, ChecklistTemplateRead

router = APIRouter(prefix="/checklists", tags=["checklists"])


@router.get("/templates", response_model=list[ChecklistTemplateRead])
def list_templates(db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    return list(db.scalars(select(ChecklistTemplate).options(selectinload(ChecklistTemplate.items))))


@router.get("/templates/{template_id}", response_model=ChecklistTemplateRead)
def get_template(template_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_user)):
    template = db.scalar(
        select(ChecklistTemplate)
        .where(ChecklistTemplate.id == template_id)
        .options(selectinload(ChecklistTemplate.items))
    )
    if not template:
        raise HTTPException(status_code=404, detail="Template não encontrado")
    return template


@router.post("/templates", response_model=ChecklistTemplateRead)
def create_template(payload: ChecklistTemplateCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    can_write(user)
    template = ChecklistTemplate(
        name=payload.name,
        equipment_type=payload.equipment_type,
        standard=payload.standard,
        is_active=payload.is_active,
    )
    template.items = [ChecklistItem(**item.model_dump()) for item in payload.items]
    db.add(template)
    db.commit()
    db.refresh(template)
    return template
