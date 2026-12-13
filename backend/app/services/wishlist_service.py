"""Wishlist business logic."""

import uuid
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wishlist import WishlistItem
from app.repositories.product_repository import ProductRepository
from app.repositories.wishlist_repository import WishlistRepository


class WishlistService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.wishlist = WishlistRepository(db)
        self.products = ProductRepository(db)

    async def list_items(self, user_id: uuid.UUID) -> List[WishlistItem]:
        return await self.wishlist.list_for_user(user_id)

    async def add_item(self, user_id: uuid.UUID, product_id: uuid.UUID) -> WishlistItem:
        product = await self.products.get_by_id(product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
        item = await self.wishlist.add(user_id, product_id)
        await self.db.commit()
        return item

    async def remove_item(self, user_id: uuid.UUID, product_id: uuid.UUID) -> None:
        removed = await self.wishlist.remove(user_id, product_id)
        if not removed:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not in wishlist")
        await self.db.commit()
