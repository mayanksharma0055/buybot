"""Wishlist endpoints."""

import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_current_active_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.common import MessageResponse
from app.schemas.misc import WishlistAddRequest, WishlistItemResponse
from app.services.wishlist_service import WishlistService

router = APIRouter(prefix="/wishlist", tags=["Wishlist"])


@router.get("", response_model=list[WishlistItemResponse])
async def list_wishlist(
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> list[WishlistItemResponse]:
    items = await WishlistService(db).list_items(user.id)
    return [WishlistItemResponse.model_validate(i) for i in items]


@router.post("", response_model=WishlistItemResponse, status_code=status.HTTP_201_CREATED)
async def add_to_wishlist(
    data: WishlistAddRequest,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> WishlistItemResponse:
    item = await WishlistService(db).add_item(user.id, data.product_id)
    return WishlistItemResponse.model_validate(item)


@router.delete("/{product_id}", response_model=MessageResponse)
async def remove_from_wishlist(
    product_id: uuid.UUID,
    user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
) -> MessageResponse:
    await WishlistService(db).remove_item(user.id, product_id)
    return MessageResponse(message="Removed from wishlist")
