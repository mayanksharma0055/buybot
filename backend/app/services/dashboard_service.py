"""Dashboard aggregation service — combines history, wishlist, and alerts into one view."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.history_repository import HistoryRepository
from app.repositories.price_alert_repository import PriceAlertRepository
from app.repositories.wishlist_repository import WishlistRepository
from app.schemas.misc import (
    DashboardResponse,
    PriceAlertResponse,
    SearchHistoryResponse,
    WishlistItemResponse,
)


class DashboardService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.history = HistoryRepository(db)
        self.wishlist = WishlistRepository(db)
        self.alerts = PriceAlertRepository(db)

    async def get_dashboard(self, user_id: uuid.UUID) -> DashboardResponse:
        recent_searches = await self.history.list_search_history(user_id, limit=10)
        wishlist_items = await self.wishlist.list_for_user(user_id)
        active_alerts = await self.alerts.list_for_user(user_id, active_only=True)
        favorite_brands = await self.history.favorite_brands(user_id, limit=5)

        return DashboardResponse(
            total_searches=len(recent_searches),
            total_wishlist_items=len(wishlist_items),
            total_price_alerts=len(active_alerts),
            recent_searches=[SearchHistoryResponse.model_validate(s) for s in recent_searches],
            recent_wishlist=[WishlistItemResponse.model_validate(w) for w in wishlist_items[:10]],
            favorite_brands=favorite_brands,
            active_price_alerts=[PriceAlertResponse.model_validate(a) for a in active_alerts],
        )
