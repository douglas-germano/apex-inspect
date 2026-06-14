from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.security import create_access_token, verify_password
from app.db.session import get_db
from app.models.user import User
from app.schemas.auth import CurrentUser, LoginRequest, TokenResponse
from app.services.audit_service import record_audit

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not user.is_active or user.anonymized_at or not verify_password(payload.password, user.hashed_password):
        record_audit(
            db,
            action="auth.login_failed",
            actor_email=payload.email,
            entity="user",
            description="Tentativa de login malsucedida",
            request=request,
        )
        raise HTTPException(status_code=401, detail="E-mail ou senha inválidos")
    token = create_access_token(str(user.id), {"role": user.role, "company_id": user.company_id})
    record_audit(
        db,
        action="auth.login",
        actor=user,
        entity="user",
        entity_id=user.id,
        description="Login realizado",
        request=request,
    )
    return TokenResponse(access_token=token, user=CurrentUser.model_validate(user))


@router.get("/me", response_model=CurrentUser)
def me(user: User = Depends(get_current_user)) -> User:
    return user
