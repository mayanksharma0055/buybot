"""Search history / viewed products business logic."""

import uuid
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.search_history import SearchHistory, ViewedProduct
from app.repositories.history_repository import HistoryRepository
from app.repositories.product_repository import ProductRepository


class HistoryService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.history = HistoryRepository(db)
        self.products = ProductRepository(db)

    async def get_search_history(self, user_id: uuid.UUID, limit: int = 20) -> List[SearchHistory]:
        return await self.history.list_search_history(user_id, limit)

    async def get_viewed_products(self, user_id: uuid.UUID, limit: int = 20) -> List[ViewedProduct]:
        return await self.history.list_viewed_products(user_id, limit)

    async def record_view(self, user_id: uuid.UUID, product_id: uuid.UUID) -> ViewedProduct:
        entry = await self.history.record_view(user_id, product_id)
        await self.products.increment_popularity(product_id, amount=0.5)
        await self.db.commit()
        return entry

    async def clear_history(self, user_id: uuid.UUID) -> None:
        await self.history.clear_search_history(user_id)
        await self.db.commit()
