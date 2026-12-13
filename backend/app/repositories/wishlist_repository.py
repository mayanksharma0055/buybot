"""Data access layer for wishlist items."""

import uuid
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.wishlist import WishlistItem


class WishlistRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: uuid.UUID) -> List[WishlistItem]:
        result = await self.db.execute(
            select(WishlistItem)
            .where(WishlistItem.user_id == user_id)
            .options(joinedload(WishlistItem.product))
            .order_by(WishlistItem.added_at.desc())
        )
        return list(result.scalars().unique().all())

    async def get(self, user_id: uuid.UUID, product_id: uuid.UUID) -> Optional[WishlistItem]:
        result = await self.db.execute(
            select(WishlistItem).where(
                WishlistItem.user_id == user_id, WishlistItem.product_id == product_id
            )
        )
        return result.scalar_one_or_none()

    async def add(self, user_id: uuid.UUID, product_id: uuid.UUID) -> WishlistItem:
        existing = await self.get(user_id, product_id)
        if existing:
            return existing
        item = WishlistItem(user_id=user_id, product_id=product_id)
        self.db.add(item)
        await self.db.flush()
        await self.db.refresh(item, attribute_names=["product"])
        return item

    async def remove(self, user_id: uuid.UUID, product_id: uuid.UUID) -> bool:
        item = await self.get(user_id, product_id)
        if item is None:
            return False
        await self.db.delete(item)
        await self.db.flush()
        return True
