"""
Import every ORM model here so that `Base.metadata` (used by Alembic
autogenerate and `init_db()`) is aware of the full schema, regardless of
which module first triggers the import.
"""

from app.models.comparison import Comparison
from app.models.price_alert import PriceAlert
from app.models.product import Product, ProductPriceHistory
from app.models.search_history import SearchHistory, ViewedProduct
from app.models.system_log import SystemLog
from app.models.user import User
from app.models.wishlist import WishlistItem

__all__ = [
    "User",
    "Product",
    "ProductPriceHistory",
    "WishlistItem",
    "SearchHistory",
    "ViewedProduct",
    "PriceAlert",
    "Comparison",
    "SystemLog",
]
