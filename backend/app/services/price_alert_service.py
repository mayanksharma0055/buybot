"""Price alert business logic."""

import uuid
from typing import List

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.price_alert import PriceAlert
from app.repositories.price_alert_repository import PriceAlertRepository
from app.repositories.product_repository import ProductRepository
from app.schemas.misc import PriceAlertCreateRequest


class PriceAlertService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.alerts = PriceAlertRepository(db)
        self.products = ProductRepository(db)

    async def list_alerts(self, user_id: uuid.UUID) -> List[PriceAlert]:
        return await self.alerts.list_for_user(user_id)

    async def create_alert(self, user_id: uuid.UUID, data: PriceAlertCreateRequest) -> PriceAlert:
        product = await self.products.get_by_id(data.product_id)
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")

        alert = await self.alerts.create(
            user_id=user_id,
            product_id=data.product_id,
            alert_type=data.alert_type,
            target_price=data.target_price,
        )
        await self.db.commit()
        return alert

    async def deactivate_alert(self, user_id: uuid.UUID, alert_id: uuid.UUID) -> None:
        removed = await self.alerts.deactivate(alert_id, user_id)
        if not removed:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
        await self.db.commit()
