"""Price tracking / price alert endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.misc import PriceAlertCreateRequest, PriceAlertResponse
from app.services.price_alert_service import PriceAlertService

router = APIRouter(prefix="/price-alerts", tags=["Price Tracking"])


@router.get("", response_model=list[PriceAlertResponse])
async def list_price_alerts(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> list[PriceAlertResponse]:
    alerts = await PriceAlertService(db).list_alerts(user.id)
    return [PriceAlertResponse.model_validate(a) for a in alerts]


@router.post("", response_model=PriceAlertResponse, status_code=status.HTTP_201_CREATED)
async def create_price_alert(
    data: PriceAlertCreateRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> PriceAlertResponse:
    alert = await PriceAlertService(db).create_alert(user.id, data)
    return PriceAlertResponse.model_validate(alert)


@router.delete("/{alert_id}", response_model=MessageResponse)
async def deactivate_price_alert(
    alert_id: uuid.UUID,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    await PriceAlertService(db).deactivate_alert(user.id, alert_id)
    return MessageResponse(message="Price alert deactivated")
