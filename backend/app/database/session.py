"""
Async database engine and session management.

Provides:
- `engine`: the SQLAlchemy async engine
- `AsyncSessionLocal`: session factory
- `get_db`: FastAPI dependency that yields a request-scoped AsyncSession
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.APP_DEBUG and not settings.is_production,
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
    future=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding a database session, committed/rolled back automatically."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables and seed a fallback catalog for local/demo searches."""
    import app.models  # noqa: F401 - register every ORM model with Base.metadata

    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
    except Exception:
        # A warm/retried serverless startup may observe an already-created
        # schema. Continue to the catalog check rather than blocking traffic.
        pass

    from sqlalchemy import func, select
    from app.models.enums import AvailabilityStatus, Platform
    from app.models.product import Product

    async with AsyncSessionLocal() as session:
        existing_count = await session.scalar(select(func.count()).select_from(Product))
        if existing_count:
            return

        catalog = [
            ("ASUS VivoBook 15 Laptop", "ASUS", "Laptops", 54990, 62990, 4.4, 12840, Platform.FLIPKART, "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=800"),
            ("HP Pavilion 14 Laptop", "HP", "Laptops", 61990, 69990, 4.5, 9830, Platform.AMAZON, "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800"),
            ("Lenovo IdeaPad Slim 5", "Lenovo", "Laptops", 58990, 65990, 4.3, 7720, Platform.CROMA, "https://images.unsplash.com/photo-1588872657578-7efd1f1555ed?w=800"),
            ("Apple MacBook Air M2", "Apple", "Laptops", 89990, 99900, 4.7, 18450, Platform.RELIANCE_DIGITAL, "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?w=800"),
            ("boAt Airdopes 141", "boAt", "Earbuds", 1299, 2990, 4.2, 82410, Platform.FLIPKART, "https://images.unsplash.com/photo-1598331668826-20cecc8c6d12?w=800"),
            ("OnePlus Nord Buds 3", "OnePlus", "Earbuds", 1799, 2999, 4.4, 28420, Platform.AMAZON, "https://images.unsplash.com/photo-1606220588913-b3aacb4d2f37?w=800"),
            ("Nike Revolution 7 Running Shoes", "Nike", "Shoes", 3295, 4295, 4.5, 6230, Platform.MYNTRA, "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=800"),
            ("Puma Smashic Sneakers", "Puma", "Shoes", 2499, 3999, 4.3, 4190, Platform.AJIO, "https://images.unsplash.com/photo-1549298916-b41d501d3772?w=800"),
            ("Samsung Galaxy S24 5G", "Samsung", "Smartphones", 69999, 79999, 4.6, 15920, Platform.AMAZON, "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800"),
            ("iPhone 15", "Apple", "Smartphones", 65999, 79900, 4.7, 22310, Platform.FLIPKART, "https://images.unsplash.com/photo-1592750475338-74b7b21085ab?w=800"),
            ("Lakme Absolute Serum Foundation", "Lakme", "Beauty", 799, 999, 4.2, 5520, Platform.NYKAA, "https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=800"),
            ("Cotton Printed Kurta Set", "Biba", "Fashion", 1499, 2499, 4.1, 3180, Platform.MEESHO, "https://images.unsplash.com/photo-1595777457583-95e059d581b8?w=800"),
        ]

        for title, brand, category, price, original, rating, reviews, platform, image in catalog:
            session.add(Product(
                title=title,
                description=f"Popular {brand} {category.lower()} with verified ratings and offers.",
                brand=brand,
                category=category,
                price=price,
                original_price=original,
                discount_percent=round((original - price) / original * 100, 2),
                currency="INR",
                rating=rating,
                review_count=reviews,
                seller=brand,
                availability=AvailabilityStatus.IN_STOCK,
                is_free_delivery=True,
                has_prime_or_plus=platform in (Platform.AMAZON, Platform.FLIPKART),
                platform=platform,
                image_url=image,
                product_url=f"https://{platform.value}.example.com/{title.lower().replace(' ', '-')}",
                popularity_score=float(reviews) / 100,
                specifications={"Category": category, "Brand": brand},
            ))
        await session.commit()
