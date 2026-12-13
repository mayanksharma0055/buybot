"""
Search aggregation service.

This is the heart of "universal product search": given a query, it fans
the request out across every registered scraper concurrently, normalizes
and upserts whatever comes back into the Product table (so results are
cached and price history accumulates), then delegates to the repository
for DB-level filtering/sorting/pagination — so a single search blends
freshly-scraped results with everything already cached from prior runs.
"""

import asyncio
import uuid
from typing import List, Optional

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis_client import build_cache_key, cache_get, cache_set
from app.models.enums import Platform
from app.models.product import Product
from app.models.search_history import SearchHistory
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductFilterParams
from app.scrapers import SCRAPER_REGISTRY, get_scraper
from app.scrapers.base import ScraperError


class SearchService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.products = ProductRepository(db)

    async def scrape_platforms(
        self, query: str, platforms: Optional[List[Platform]] = None, max_results_per_platform: int = 20
    ) -> int:
        """
        Concurrently scrape the requested platforms (or all of them) for
        `query`, upserting every result into the Product table. Returns the
        number of products successfully scraped and stored. Individual
        platform failures are logged and skipped rather than failing the
        whole search — a user should still get results from the 6 sites
        that worked even if 2 are temporarily blocking us.
        """
        targets = platforms or list(SCRAPER_REGISTRY.keys())

        async def run_one(platform: Platform):
            scraper = get_scraper(platform)
            try:
                return await scraper.search(query, max_results=max_results_per_platform)
            except ScraperError as exc:
                logger.warning(f"scrape failed for {platform.value}: {exc.message}")
                return []
            except Exception as exc:  # noqa: BLE001
                logger.error(f"unexpected error scraping {platform.value}: {exc}")
                return []

        results_per_platform = await asyncio.gather(*(run_one(p) for p in targets))

        stored_count = 0
        for platform_results in results_per_platform:
            for product_data in platform_results:
                try:
                    await self.products.upsert_from_scrape(product_data)
                    stored_count += 1
                except Exception as exc:  # noqa: BLE001
                    logger.error(f"failed to upsert scraped product: {exc}")
                    continue

        if stored_count:
            await self.db.commit()

        return stored_count

    async def search(
        self,
        filters: ProductFilterParams,
        user_id: Optional[uuid.UUID] = None,
        session_id: Optional[str] = None,
        refresh_from_web: bool = True,
    ) -> tuple[List[Product], int]:
        """
        Full search flow: optionally trigger a live re-scrape (cached for
        SCRAPER_CACHE_TTL_SECONDS so rapid repeat searches don't hammer the
        target sites), then query the local Product cache with filters,
        and log the search to history.
        """
        if refresh_from_web and filters.query:
            cache_key = build_cache_key("search_triggered", filters.query.lower().strip())
            already_triggered_recently = await cache_get(cache_key)
            if not already_triggered_recently:
                await self.scrape_platforms(filters.query, platforms=filters.platform)
                await cache_set(cache_key, True, ttl_seconds=120)

        products, total = await self.products.search(filters)

        await self._log_search(filters, total, user_id, session_id)

        return products, total

    async def _log_search(
        self, filters: ProductFilterParams, result_count: int, user_id: Optional[uuid.UUID], session_id: Optional[str]
    ) -> None:
        if not filters.query:
            return
        entry = SearchHistory(
            user_id=user_id,
            session_id=session_id,
            query=filters.query,
            filters_applied=filters.model_dump_json(exclude={"query"}),
            result_count=result_count,
        )
        self.db.add(entry)
        await self.db.commit()
