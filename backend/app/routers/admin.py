"""Admin panel endpoints. Every route here requires an authenticated admin user."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_admin_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.admin import (
    AdminDashboardResponse,
    AdminUserResponse,
    AdminUserUpdateRequest,
    LogEntryResponse,
    SystemStatusResponse,
)
from app.schemas.common import PaginatedResponse
from app.services.admin_service import AdminService

router = APIRouter(prefix="/admin", tags=["Admin"], dependencies=[Depends(get_current_admin_user)])


@router.get("/dashboard", response_model=AdminDashboardResponse)
async def admin_dashboard(db: AsyncSession = Depends(get_db)) -> AdminDashboardResponse:
    return await AdminService(db).get_dashboard()


@router.get("/system-status", response_model=SystemStatusResponse)
async def system_status(db: AsyncSession = Depends(get_db)) -> SystemStatusResponse:
    return await AdminService(db).get_system_status()


@router.get("/users", response_model=PaginatedResponse[AdminUserResponse])
async def list_users(
    page: int = 1, page_size: int = 20, db: AsyncSession = Depends(get_db)
) -> PaginatedResponse[AdminUserResponse]:
    offset = (page - 1) * page_size
    users, total = await AdminService(db).list_users(offset, page_size)
    return PaginatedResponse.build(
        items=[AdminUserResponse.model_validate(u) for u in users],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.patch("/users/{user_id}", response_model=AdminUserResponse)
async def update_user(
    user_id: uuid.UUID, data: AdminUserUpdateRequest, db: AsyncSession = Depends(get_db)
) -> AdminUserResponse:
    user = await AdminService(db).update_user(user_id, data)
    return AdminUserResponse.model_validate(user)


@router.get("/logs", response_model=list[LogEntryResponse])
async def list_logs(
    limit: int = 100,
    level: str | None = Query(default=None),
    db: AsyncSession = Depends(get_db),
) -> list[LogEntryResponse]:
    logs = await AdminService(db).list_logs(limit, level)
    return [LogEntryResponse.model_validate(log) for log in logs]
