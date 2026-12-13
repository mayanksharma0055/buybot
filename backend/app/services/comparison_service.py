"""
Product comparison logic.

Given 2-4 product IDs, fetches them and computes three highlighted winners:
lowest price, highest rating, and "best value" (a composite score
balancing price against rating, so the cheapest item doesn't automatically
win if it's rated much worse than the alternatives).
"""

import uuid
from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.product import Product
from app.repositories.product_repository import ProductRepository


class ComparisonService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.products = ProductRepository(db)

    async def compare(self, product_ids: List[uuid.UUID]) -> dict:
        products = await self.products.get_by_ids(product_ids)
        if len(products) != len(set(product_ids)):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="One or more products could not be found",
            )

        # Preserve the order the caller requested
        by_id = {p.id: p for p in products}
        ordered = [by_id[pid] for pid in product_ids]

        lowest_price = min(ordered, key=lambda p: p.price)
        rated = [p for p in ordered if p.rating is not None]
        highest_rating = max(rated, key=lambda p: p.rating) if rated else None
        best_value = self._compute_best_value(ordered)

        return {
            "products": ordered,
            "lowest_price_id": lowest_price.id,
            "highest_rating_id": highest_rating.id if highest_rating else None,
            "best_value_id": best_value.id if best_value else None,
        }

    @staticmethod
    def _compute_best_value(products: List[Product]) -> Optional[Product]:
        """
        Normalizes price (lower is better) and rating (higher is better)
        to 0-1 scales, then scores each product as 0.6 * price_score +
        0.4 * rating_score. Weighs price slightly more heavily since it's
        the more decisive factor for most shoppers, but a much better
        rating can still overcome a moderately higher price.
        """
        if not products:
            return None

        prices = [p.price for p in products]
        min_price, max_price = min(prices), max(prices)
        price_range = max_price - min_price or 1

        ratings = [p.rating for p in products if p.rating is not None]
        min_rating = min(ratings) if ratings else 0
        max_rating = max(ratings) if ratings else 5
        rating_range = (max_rating - min_rating) or 1

        best_product, best_score = None, -1.0
        for p in products:
            price_score = 1 - ((p.price - min_price) / price_range)
            rating_score = ((p.rating - min_rating) / rating_range) if p.rating is not None else 0.5
            score = 0.6 * price_score + 0.4 * rating_score
            if score > best_score:
                best_score = score
                best_product = p

        return best_product
