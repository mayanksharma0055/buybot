"""Data access layer for the admin panel: user management, analytics, logs."""

import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.models.search_history import SearchHistory, ViewedProduct
from app.models.system_log import SystemLog
from app.models.user import User
from app.models.wishlist import WishlistItem


class AdminRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    # ---------- Users ----------

    async def list_users(self, offset: int = 0, limit: int = 20) -> tuple[List[User], int]:
        result = await self.db.execute(select(User).order_by(User.created_at.desc()).offset(offset).limit(limit))
        users = list(result.scalars().all())
        total = (await self.db.execute(select(func.count()).select_from(User))).scalar_one()
        return users, total

    async def count_users(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(User))
        return result.scalar_one()

    async def count_active_users(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(User).where(User.is_active.is_(True)))
        return result.scalar_one()

    async def get_user(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    # ---------- Products ----------

    async def count_products(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(Product))
        return result.scalar_one()

    async def top_products(self, limit: int = 10) -> List[dict]:
        view_counts = (
            select(ViewedProduct.product_id, func.count(ViewedProduct.id).label("view_count"))
            .group_by(ViewedProduct.product_id)
            .subquery()
        )
        wishlist_counts = (
            select(WishlistItem.product_id, func.count(WishlistItem.id).label("wishlist_count"))
            .group_by(WishlistItem.product_id)
            .subquery()
        )
        stmt = (
            select(
                Product.id,
                Product.title,
                Product.platform,
                func.coalesce(view_counts.c.view_count, 0).label("view_count"),
                func.coalesce(wishlist_counts.c.wishlist_count, 0).label("wishlist_count"),
            )
            .outerjoin(view_counts, view_counts.c.product_id == Product.id)
            .outerjoin(wishlist_counts, wishlist_counts.c.product_id == Product.id)
            .order_by(Product.popularity_score.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return [dict(row._mapping) for row in result.all()]

    # ---------- Analytics ----------

    async def searches_today(self) -> int:
        start_of_day = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        result = await self.db.execute(
            select(func.count()).select_from(SearchHistory).where(SearchHistory.searched_at >= start_of_day)
        )
        return result.scalar_one()

    async def searches_last_7_days(self) -> List[dict]:
        since = datetime.now(timezone.utc) - timedelta(days=7)
        stmt = (
            select(
                func.date(SearchHistory.searched_at).label("date"),
                func.count(SearchHistory.id).label("search_count"),
            )
            .where(SearchHistory.searched_at >= since)
            .group_by(func.date(SearchHistory.searched_at))
            .order_by(func.date(SearchHistory.searched_at))
        )
        result = await self.db.execute(stmt)
        return [{"date": str(row.date), "search_count": row.search_count} for row in result.all()]

    # ---------- Logs ----------

    async def add_log(self, level: str, message: str, source: str) -> SystemLog:
        entry = SystemLog(level=level, message=message, source=source)
        self.db.add(entry)
        await self.db.flush()
        return entry

    async def list_logs(self, limit: int = 100, level: Optional[str] = None) -> List[SystemLog]:
        stmt = select(SystemLog).order_by(SystemLog.created_at.desc()).limit(limit)
        if level:
            stmt = stmt.where(SystemLog.level == level.upper())
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
