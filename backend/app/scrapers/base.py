"""
Abstract base scraper.

Every platform scraper (amazon.py, flipkart.py, myntra.py, ajio.py, ...)
subclasses `BaseScraper` and implements `search()`. This guarantees every
scraper returns a list of `ProductCreate` objects conforming to the same
canonical schema, so the aggregation service never needs to know which
platform a result came from.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from app.models.enums import Platform
from app.schemas.product import ProductCreate


class ScraperError(Exception):
    """Raised when a scraper fails to retrieve or parse results."""

    def __init__(self, platform: Platform, message: str):
        self.platform = platform
        self.message = message
        super().__init__(f"[{platform.value}] {message}")


class BaseScraper(ABC):
    platform: Platform

    def __init__(self, timeout: int = 15, max_retries: int = 3):
        self.timeout = timeout
        self.max_retries = max_retries

    @abstractmethod
    async def search(self, query: str, max_results: int = 20) -> List[ProductCreate]:
        """Search the platform for `query` and return up to `max_results` products."""
        raise NotImplementedError

    @staticmethod
    def parse_price(raw: Optional[str]) -> Optional[float]:
        """Normalize a raw price string like '₹1,29,900' or 'Rs. 999.00' into a float."""
        if not raw:
            return None
        cleaned = "".join(ch for ch in raw if ch.isdigit() or ch == ".")
        if not cleaned:
            return None
        try:
            return float(cleaned)
        except ValueError:
            return None

    @staticmethod
    def parse_rating(raw: Optional[str]) -> Optional[float]:
        """Normalize a raw rating string like '4.3 out of 5 stars' into a float 0-5."""
        if not raw:
            return None
        cleaned = raw.strip().split(" ")[0].replace(",", ".")
        try:
            value = float(cleaned)
            return max(0.0, min(5.0, value))
        except ValueError:
            return None

    @staticmethod
    def parse_review_count(raw: Optional[str]) -> Optional[int]:
        """Normalize a raw review-count string like '12,345 ratings' into an int."""
        if not raw:
            return None
        cleaned = "".join(ch for ch in raw if ch.isdigit())
        return int(cleaned) if cleaned else None

    @staticmethod
    def compute_discount(price: Optional[float], original_price: Optional[float]) -> Optional[float]:
        if price is None or not original_price or original_price <= price:
            return None
        return round((original_price - price) / original_price * 100, 2)
