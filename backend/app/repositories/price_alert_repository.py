"""Data access layer for price alerts."""

import uuid
from datetime import datetime
from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models.enums import AlertType
from app.models.price_alert import PriceAlert


class PriceAlertRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def list_for_user(self, user_id: uuid.UUID, active_only: bool = False) -> List[PriceAlert]:
        stmt = (
            select(PriceAlert)
            .where(PriceAlert.user_id == user_id)
            .options(joinedload(PriceAlert.product))
            .order_by(PriceAlert.created_at.desc())
        )
        if active_only:
            stmt = stmt.where(PriceAlert.is_active.is_(True))
        result = await self.db.execute(stmt)
        return list(result.scalars().unique().all())

    async def get(self, alert_id: uuid.UUID) -> Optional[PriceAlert]:
        result = await self.db.execute(select(PriceAlert).where(PriceAlert.id == alert_id))
        return result.scalar_one_or_none()

    async def create(
        self, user_id: uuid.UUID, product_id: uuid.UUID, alert_type: AlertType, target_price: Optional[float]
    ) -> PriceAlert:
        alert = PriceAlert(
            user_id=user_id, product_id=product_id, alert_type=alert_type, target_price=target_price
        )
        self.db.add(alert)
        await self.db.flush()
        await self.db.refresh(alert, attribute_names=["product"])
        return alert

    async def deactivate(self, alert_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        alert = await self.get(alert_id)
        if alert is None or alert.user_id != user_id:
            return False
        alert.is_active = False
        await self.db.flush()
        return True

    async def get_all_active(self) -> List[PriceAlert]:
        result = await self.db.execute(
            select(PriceAlert)
            .where(PriceAlert.is_active.is_(True))
            .options(joinedload(PriceAlert.product), joinedload(PriceAlert.user))
        )
        return list(result.scalars().unique().all())

    async def mark_triggered(self, alert: PriceAlert, when: datetime) -> None:
        alert.triggered_at = when
        alert.last_notified_at = when
        await self.db.flush()
