"""Admin panel business logic."""

import uuid
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.celery_app import celery_app
from app.core.redis_client import get_redis
from app.models.user import User
from app.repositories.admin_repository import AdminRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.admin import (
    AdminDashboardResponse,
    AdminUserUpdateRequest,
    PopularProductEntry,
    SearchAnalyticsPoint,
    SystemStatusResponse,
)
from app.scrapers import SCRAPER_REGISTRY


class AdminService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.admin = AdminRepository(db)
        self.products = ProductRepository(db)

    async def get_dashboard(self) -> AdminDashboardResponse:
        total_users = await self.admin.count_users()
        active_users = await self.admin.count_active_users()
        total_products = await self.admin.count_products()
        searches_today = await self.admin.searches_today()
        searches_7d_raw = await self.admin.searches_last_7_days()
        top_products_raw = await self.admin.top_products(limit=10)
        system_status = await self.get_system_status()

        return AdminDashboardResponse(
            total_users=total_users,
            total_active_users=active_users,
            total_products=total_products,
            total_searches_today=searches_today,
            searches_last_7_days=[SearchAnalyticsPoint(**row) for row in searches_7d_raw],
            top_products=[
                PopularProductEntry(
                    product_id=row["id"],
                    title=row["title"],
                    platform=row["platform"],
                    view_count=row["view_count"],
                    wishlist_count=row["wishlist_count"],
                )
                for row in top_products_raw
            ],
            system_status=system_status,
        )

    async def get_system_status(self) -> SystemStatusResponse:
        db_status = "healthy"
        try:
            await self.db.execute(text("SELECT 1"))
        except Exception:
            db_status = "unhealthy"

        redis_status = "healthy"
        try:
            redis = get_redis()
            await redis.ping()
        except Exception:
            redis_status = "unhealthy"

        celery_status = "unknown"
        try:
            inspector = celery_app.control.inspect(timeout=1.0)
            active = inspector.ping() if inspector else None
            celery_status = "healthy" if active else "unreachable"
        except Exception:
            celery_status = "unreachable"

        total_products = await self.admin.count_products()

        return SystemStatusResponse(
            database_status=db_status,
            redis_status=redis_status,
            celery_status=celery_status,
            active_scrapers=[p.value for p in SCRAPER_REGISTRY.keys()],
            total_products_cached=total_products,
            last_scrape_run_at=None,
        )

    async def list_users(self, offset: int, limit: int):
        return await self.admin.list_users(offset, limit)

    async def update_user(self, user_id: uuid.UUID, data: AdminUserUpdateRequest) -> User:
        user = await self.admin.get_user(user_id)
        if user is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
        for field, value in data.model_dump(exclude_unset=True).items():
            setattr(user, field, value)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def list_logs(self, limit: int = 100, level: Optional[str] = None):
        return await self.admin.list_logs(limit, level)
