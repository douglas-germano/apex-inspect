from __future__ import annotations

from fastapi import APIRouter

from app.api import auth, checklists, companies, dashboard, equipment, inspections, privacy, reports, users

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(privacy.router)
api_router.include_router(users.router)
api_router.include_router(companies.router)
api_router.include_router(equipment.router)
api_router.include_router(inspections.router)
api_router.include_router(checklists.router)
api_router.include_router(reports.router)
api_router.include_router(dashboard.router)
