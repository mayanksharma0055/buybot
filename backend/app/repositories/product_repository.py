"""Data access layer for Product records: filtered search, upsert, comparison, popularity."""

import uuid
from datetime import datetime, timezone
from typing import List, Optional, Sequence

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import AvailabilityStatus, Platform, SortOption
from app.models.product import Product, ProductPriceHistory
from app.schemas.product import ProductCreate, ProductFilterParams


class ProductRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, product_id: uuid.UUID) -> Optional[Product]:
        result = await self.db.execute(select(Product).where(Product.id == product_id))
        return result.scalar_one_or_none()

    async def get_by_ids(self, product_ids: Sequence[uuid.UUID]) -> List[Product]:
        result = await self.db.execute(select(Product).where(Product.id.in_(product_ids)))
        return list(result.scalars().all())

    async def get_by_platform_url(self, platform: Platform, product_url: str) -> Optional[Product]:
        result = await self.db.execute(
            select(Product).where(Product.platform == platform, Product.product_url == product_url)
        )
        return result.scalar_one_or_none()

    async def upsert_from_scrape(self, data: ProductCreate) -> Product:
        """
        Insert a freshly scraped product, or update the existing row (matched
        on platform + product_url) if it's already cached. Also appends a
        price-history snapshot when the price has changed.
        """
        existing = await self.get_by_platform_url(data.platform, data.product_url)
        payload = data.model_dump()

        if existing is None:
            product = Product(**payload, last_scraped_at=datetime.now(timezone.utc))
            self.db.add(product)
            await self.db.flush()
            await self.db.refresh(product)
            self.db.add(ProductPriceHistory(product_id=product.id, price=product.price))
            return product

        price_changed = existing.price != data.price
        for field, value in payload.items():
            setattr(existing, field, value)
        existing.last_scraped_at = datetime.now(timezone.utc)
        await self.db.flush()

        if price_changed:
            self.db.add(ProductPriceHistory(product_id=existing.id, price=data.price))
            await self.db.flush()

        await self.db.refresh(existing)
        return existing

    async def search(self, filters: ProductFilterParams) -> tuple[List[Product], int]:
        stmt = select(Product)

        if filters.query:
            like_pattern = f"%{filters.query.lower()}%"
            stmt = stmt.where(func.lower(Product.title).like(like_pattern))
        if filters.min_price is not None:
            stmt = stmt.where(Product.price >= filters.min_price)
        if filters.max_price is not None:
            stmt = stmt.where(Product.price <= filters.max_price)
        if filters.brand:
            stmt = stmt.where(Product.brand.in_(filters.brand))
        if filters.category:
            stmt = stmt.where(Product.category == filters.category)
        if filters.min_rating is not None:
            stmt = stmt.where(Product.rating >= filters.min_rating)
        if filters.min_discount is not None:
            stmt = stmt.where(Product.discount_percent >= filters.min_discount)
        if filters.color:
            stmt = stmt.where(Product.color == filters.color)
        if filters.size:
            stmt = stmt.where(Product.size == filters.size)
        if filters.platform:
            stmt = stmt.where(Product.platform.in_(filters.platform))
        if filters.in_stock_only:
            stmt = stmt.where(Product.availability == AvailabilityStatus.IN_STOCK)
        if filters.free_delivery_only:
            stmt = stmt.where(Product.is_free_delivery.is_(True))

        count_stmt = select(func.count()).select_from(stmt.subquery())
        total = (await self.db.execute(count_stmt)).scalar_one()

        stmt = self._apply_sort(stmt, filters.sort_by)
        stmt = stmt.offset((filters.page - 1) * filters.page_size).limit(filters.page_size)

        result = await self.db.execute(stmt)
        return list(result.scalars().all()), total

    @staticmethod
    def _apply_sort(stmt, sort_by: SortOption):
        if sort_by == SortOption.PRICE_LOW_TO_HIGH:
            return stmt.order_by(Product.price.asc())
        if sort_by == SortOption.PRICE_HIGH_TO_LOW:
            return stmt.order_by(Product.price.desc())
        if sort_by == SortOption.RATING:
            return stmt.order_by(Product.rating.desc().nulls_last())
        if sort_by == SortOption.POPULARITY:
            return stmt.order_by(Product.popularity_score.desc())
        if sort_by == SortOption.NEWEST:
            return stmt.order_by(Product.created_at.desc())
        return stmt.order_by(Product.popularity_score.desc(), Product.rating.desc().nulls_last())

    async def increment_popularity(self, product_id: uuid.UUID, amount: float = 1.0) -> None:
        await self.db.execute(
            update(Product)
            .where(Product.id == product_id)
            .values(popularity_score=Product.popularity_score + amount)
        )
        await self.db.flush()

    async def get_top_by_popularity(self, limit: int = 10, category: Optional[str] = None) -> List[Product]:
        stmt = select(Product).order_by(Product.popularity_score.desc()).limit(limit)
        if category:
            stmt = stmt.where(Product.category == category)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_price_history(self, product_id: uuid.UUID) -> List[ProductPriceHistory]:
        result = await self.db.execute(
            select(ProductPriceHistory)
            .where(ProductPriceHistory.product_id == product_id)
            .order_by(ProductPriceHistory.recorded_at.asc())
        )
        return list(result.scalars().all())

    async def count_all(self) -> int:
        result = await self.db.execute(select(func.count()).select_from(Product))
        return result.scalar_one()
