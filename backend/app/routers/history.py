"""Search history and viewed-products endpoints."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.misc import SearchHistoryResponse, ViewedProductResponse
from app.services.history_service import HistoryService

router = APIRouter(prefix="/history", tags=["History"])


@router.get("/search", response_model=list[SearchHistoryResponse])
async def get_search_history(
    limit: int = 20,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> list[SearchHistoryResponse]:
    history = await HistoryService(db).get_search_history(user.id, limit)
    return [SearchHistoryResponse.model_validate(h) for h in history]


@router.delete("/search", response_model=MessageResponse)
async def clear_search_history(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    await HistoryService(db).clear_history(user.id)
    return MessageResponse(message="Search history cleared")


@router.get("/viewed", response_model=list[ViewedProductResponse])
async def get_viewed_products(
    limit: int = 20,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> list[ViewedProductResponse]:
    viewed = await HistoryService(db).get_viewed_products(user.id, limit)
    return [ViewedProductResponse.model_validate(v) for v in viewed]


@router.post("/viewed/{product_id}", response_model=ViewedProductResponse)
async def record_product_view(
    product_id: uuid.UUID,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> ViewedProductResponse:
    entry = await HistoryService(db).record_view(user.id, product_id)
    return ViewedProductResponse.model_validate(entry)
