"""Data access layer for search history and viewed products."""

import uuid
from typing import List

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.search_history import SearchHistory, ViewedProduct


class HistoryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_search_history(self, user_id: uuid.UUID, limit: int = 20) -> List[SearchHistory]:
        result = await self.db.execute(
            select(SearchHistory)
            .where(SearchHistory.user_id == user_id)
            .order_by(SearchHistory.searched_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())

    async def list_viewed_products(self, user_id: uuid.UUID, limit: int = 20) -> List[ViewedProduct]:
        result = await self.db.execute(
            select(ViewedProduct)
            .where(ViewedProduct.user_id == user_id)
            .options(joinedload(ViewedProduct.product))
            .order_by(ViewedProduct.viewed_at.desc())
            .limit(limit)
        )
        return list(result.scalars().unique().all())

    async def record_view(self, user_id: uuid.UUID, product_id: uuid.UUID) -> ViewedProduct:
        entry = ViewedProduct(user_id=user_id, product_id=product_id)
        self.db.add(entry)
        await self.db.flush()
        await self.db.refresh(entry, attribute_names=["product"])
        return entry

    async def clear_search_history(self, user_id: uuid.UUID) -> None:
        result = await self.db.execute(select(SearchHistory).where(SearchHistory.user_id == user_id))
        for entry in result.scalars().all():
            await self.db.delete(entry)
        await self.db.flush()

    async def favorite_brands(self, user_id: uuid.UUID, limit: int = 5) -> List[str]:
        """Derives the user's most-viewed product brands from their view history."""
        from sqlalchemy import func

        from app.models.product import Product

        result = await self.db.execute(
            select(Product.brand, func.count(ViewedProduct.id).label("cnt"))
            .join(ViewedProduct, ViewedProduct.product_id == Product.id)
            .where(ViewedProduct.user_id == user_id, Product.brand.is_not(None))
            .group_by(Product.brand)
            .order_by(func.count(ViewedProduct.id).desc())
            .limit(limit)
        )
        return [row[0] for row in result.all()]
