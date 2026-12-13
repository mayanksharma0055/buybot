"""Schemas for the admin panel: user management, analytics, system status, logs."""

import uuid
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr

from app.models.enums import Platform


class AdminUserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    full_name: str
    email: EmailStr
    is_active: bool
    is_admin: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None


class AdminUserUpdateRequest(BaseModel):
    is_active: Optional[bool] = None
    is_admin: Optional[bool] = None


class SearchAnalyticsPoint(BaseModel):
    date: str
    search_count: int


class PopularProductEntry(BaseModel):
    product_id: uuid.UUID
    title: str
    platform: Platform
    view_count: int
    wishlist_count: int


class SystemStatusResponse(BaseModel):
    database_status: str
    redis_status: str
    celery_status: str
    active_scrapers: List[str]
    total_products_cached: int
    last_scrape_run_at: Optional[datetime] = None


class LogEntryResponse(BaseModel):
    id: uuid.UUID
    level: str
    message: str
    source: str
    created_at: datetime


class AdminDashboardResponse(BaseModel):
    total_users: int
    total_active_users: int
    total_products: int
    total_searches_today: int
    searches_last_7_days: List[SearchAnalyticsPoint]
    top_products: List[PopularProductEntry]
    system_status: SystemStatusResponse
