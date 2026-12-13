import asyncio

from app.database.session import AsyncSessionLocal
from app.models.enums import Platform
from app.repositories.product_repository import ProductRepository
from app.schemas.product import ProductFilterParams
from app.services.search_service import SearchService


async def main():
    async with AsyncSessionLocal() as db:
        stored = await SearchService(db).scrape_platforms(
            "laptop", platforms=[Platform.FLIPKART], max_results_per_platform=5
        )
        print("stored", stored)
        products, total = await ProductRepository(db).search(
            ProductFilterParams(query="laptop", page=1, page_size=20)
        )
        print("database", total, [item.title for item in products])


asyncio.run(main())
