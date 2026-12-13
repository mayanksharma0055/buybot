"""
Product model.

Represents a single product listing as scraped/aggregated from a given
e-commerce platform. Products are upserted (unique on platform + product_url)
each time a scrape refreshes them, so this table doubles as a cache layer
backing search results, comparisons, wishlists, and price history.
"""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum as SAEnum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base
from app.models.enums import AvailabilityStatus, Platform
from app.models.mixins import TimestampMixin, UUIDPKMixin


class Product(Base, UUIDPKMixin, TimestampMixin):
    __tablename__ = "products"
    __table_args__ = (
        UniqueConstraint("platform", "product_url", name="uq_product_platform_url"),
        Index("ix_products_title", "title"),
        Index("ix_products_category", "category"),
        Index("ix_products_price", "price"),
    )

    title: Mapped[str] = mapped_column(String(500), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    brand: Mapped[Optional[str]] = mapped_column(String(150), nullable=True, index=True)
    category: Mapped[Optional[str]] = mapped_column(String(150), nullable=True, index=True)
    subcategory: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)

    price: Mapped[float] = mapped_column(Float, nullable=False)
    original_price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    discount_percent: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    currency: Mapped[str] = mapped_column(String(10), default="INR", nullable=False)

    rating: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    review_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, default=0)

    seller: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    availability: Mapped[AvailabilityStatus] = mapped_column(
    SAEnum(
        AvailabilityStatus,
        values_callable=lambda enum: [e.value for e in enum],
    ),
    default=AvailabilityStatus.UNKNOWN,
    nullable=False,
    )

    delivery_date: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    is_free_delivery: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    has_prime_or_plus: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    platform: Mapped[Platform] = mapped_column(
    SAEnum(
        Platform,
        values_callable=lambda enum: [e.value for e in enum],
    ),
    nullable=False,
    index=True,
)
    image_url: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)
    product_url: Mapped[str] = mapped_column(String(1000), nullable=False)

    # Free-form key/value spec sheet, e.g. {"RAM": "16GB", "Storage": "512GB SSD"}
    specifications: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    color: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    size: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # Popularity score computed by the recommendation engine (views + purchases proxy)
    popularity_score: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    last_scraped_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # ---------- Relationships ----------
    price_history: Mapped[List["ProductPriceHistory"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    wishlist_items: Mapped[List["WishlistItem"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )
    price_alerts: Mapped[List["PriceAlert"]] = relationship(
        back_populates="product", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<Product id={self.id} title={self.title[:40]!r} platform={self.platform}>"


class ProductPriceHistory(Base, UUIDPKMixin):
    """Snapshot of a product's price at a point in time, used for price-drop tracking."""

    __tablename__ = "product_price_history"

    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    price: Mapped[float] = mapped_column(Float, nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default="now()", nullable=False
    )

    product: Mapped["Product"] = relationship(back_populates="price_history")
