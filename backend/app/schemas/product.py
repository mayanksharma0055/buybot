"""
Product schemas.

`ProductBase` is the canonical product contract that EVERY scraper
(amazon.py, flipkart.py, myntra.py, ajio.py, ...) must populate before
handing results back to the aggregation service. Keeping this schema
platform-agnostic is what lets us plug in new scrapers without touching
downstream code (search, comparison, recommendations, wishlist).
"""

import uuid
from datetime import datetime
from typing import Dict, List, Optional

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

from app.models.enums import AvailabilityStatus, Platform, SortOption


class ProductBase(BaseModel):
    """Canonical product shape returned by every scraper."""

    title: str = Field(min_length=1, max_length=500)
    description: Optional[str] = None

    brand: Optional[str] = None
    category: Optional[str] = None
    subcategory: Optional[str] = None

    price: float = Field(ge=0)
    original_price: Optional[float] = Field(default=None, ge=0)
    discount_percent: Optional[float] = Field(default=None, ge=0, le=100)
    currency: str = "INR"

    rating: Optional[float] = Field(default=None, ge=0, le=5)
    review_count: Optional[int] = Field(default=0, ge=0)

    seller: Optional[str] = None
    availability: AvailabilityStatus = AvailabilityStatus.UNKNOWN

    delivery_date: Optional[str] = None
    is_free_delivery: bool = False
    has_prime_or_plus: bool = False

    platform: Platform
    image_url: Optional[str] = None
    product_url: str

    specifications: Optional[Dict[str, str]] = None
    color: Optional[str] = None
    size: Optional[str] = None

    @field_validator("discount_percent", mode="before")
    @classmethod
    def compute_discount_if_missing(cls, v, info):
        """Derive discount % from price/original_price if the scraper didn't supply one."""
        if v is not None:
            return v
        data = info.data
        price = data.get("price")
        original_price = data.get("original_price")
        if price is not None and original_price and original_price > price:
            return round((original_price - price) / original_price * 100, 2)
        return None


class ProductCreate(ProductBase):
    """Used internally when upserting a scraped product into the DB."""
    pass


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    popularity_score: float = 0.0
    last_scraped_at: Optional[datetime] = None
    created_at: datetime


class ProductSummary(BaseModel):
    """Lightweight product shape used in lists/history where full detail isn't needed."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    price: float
    original_price: Optional[float] = None
    discount_percent: Optional[float] = None
    rating: Optional[float] = None
    image_url: Optional[str] = None
    platform: Platform


# ---------- Search / Filters ----------

class ProductFilterParams(BaseModel):
    query: Optional[str] = None
    min_price: Optional[float] = Field(default=None, ge=0)
    max_price: Optional[float] = Field(default=None, ge=0)
    brand: Optional[List[str]] = None
    category: Optional[str] = None
    min_rating: Optional[float] = Field(default=None, ge=0, le=5)
    min_discount: Optional[float] = Field(default=None, ge=0, le=100)
    color: Optional[str] = None
    size: Optional[str] = None
    platform: Optional[List[Platform]] = None
    in_stock_only: bool = False
    free_delivery_only: bool = False
    sort_by: SortOption = SortOption.RELEVANCE
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)

    @field_validator("max_price")
    @classmethod
    def validate_price_range(cls, v, info):
        min_price = info.data.get("min_price")
        if v is not None and min_price is not None and v < min_price:
            raise ValueError("max_price must be greater than or equal to min_price")
        return v


class ComparisonRequest(BaseModel):
    product_ids: List[uuid.UUID] = Field(min_length=2, max_length=4)


class ComparisonResponse(BaseModel):
    products: List[ProductResponse]
    best_value_id: Optional[uuid.UUID] = None
    lowest_price_id: Optional[uuid.UUID] = None
    highest_rating_id: Optional[uuid.UUID] = None
