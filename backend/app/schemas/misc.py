"""Schemas for wishlist, price alerts, search history, and AI recommendations."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import AlertType
from app.schemas.product import ProductResponse, ProductSummary


# ---------- Wishlist ----------

class WishlistAddRequest(BaseModel):
    product_id: uuid.UUID


class WishlistItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product: ProductResponse
    added_at: datetime


# ---------- Price Alerts ----------

class PriceAlertCreateRequest(BaseModel):
    product_id: uuid.UUID
    alert_type: AlertType
    target_price: Optional[float] = Field(default=None, ge=0)


class PriceAlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product: ProductSummary
    alert_type: AlertType
    target_price: Optional[float] = None
    is_active: bool
    triggered_at: Optional[datetime] = None
    created_at: datetime


# ---------- Search History ----------

class SearchHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    query: str
    result_count: int
    searched_at: datetime


class ViewedProductResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product: ProductSummary
    viewed_at: datetime


# ---------- AI Assistant ----------

class ChatMessageRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    conversation_id: Optional[str] = None


class ChatMessageResponse(BaseModel):
    reply: str
    conversation_id: str
    recommended_products: List[ProductSummary] = []


# ---------- Dashboard ----------

class DashboardResponse(BaseModel):
    total_searches: int
    total_wishlist_items: int
    total_price_alerts: int
    recent_searches: List[SearchHistoryResponse]
    recent_wishlist: List[WishlistItemResponse]
    favorite_brands: List[str]
    active_price_alerts: List[PriceAlertResponse]
