"""Search endpoints: universal multi-platform product search, product detail, price history."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import get_optional_current_user
from app.database.session import get_db
from app.models.enums import Platform, SortOption
from app.models.user import User
from app.repositories.product_repository import ProductRepository
from app.schemas.common import PaginatedResponse
from app.schemas.product import ProductFilterParams, ProductResponse
from app.services.search_service import SearchService

router = APIRouter(tags=["Search"])


@router.get("/search", response_model=PaginatedResponse[ProductResponse])
async def search_products(
    request: Request,
    query: Optional[str] = Query(default=None, alias="q"),
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    brand: Optional[List[str]] = Query(default=None),
    category: Optional[str] = None,
    min_rating: Optional[float] = None,
    min_discount: Optional[float] = None,
    color: Optional[str] = None,
    size: Optional[str] = None,
    platform: Optional[List[Platform]] = Query(default=None),
    in_stock_only: bool = False,
    free_delivery_only: bool = False,
    sort_by: SortOption = SortOption.RELEVANCE,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    user: Optional[User] = Depends(get_optional_current_user),
) -> PaginatedResponse[ProductResponse]:
    filters = ProductFilterParams(
        query=query,
        min_price=min_price,
        max_price=max_price,
        brand=brand,
        category=category,
        min_rating=min_rating,
        min_discount=min_discount,
        color=color,
        size=size,
        platform=platform,
        in_stock_only=in_stock_only,
        free_delivery_only=free_delivery_only,
        sort_by=sort_by,
        page=page,
        page_size=page_size,
    )

    session_id = request.headers.get("X-Session-Id")
    products, total = await SearchService(db).search(
        filters,
        user_id=user.id if user else None,
        session_id=session_id,
    )

    return PaginatedResponse.build(
        items=[ProductResponse.model_validate(p) for p in products],
        total=total,
        page=page,
        page_size=page_size,
    )


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(product_id: uuid.UUID, db: AsyncSession = Depends(get_db)) -> ProductResponse:
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    await repo.increment_popularity(product_id, amount=1.0)
    await db.commit()
    return ProductResponse.model_validate(product)


@router.get("/products/{product_id}/price-history")
async def get_price_history(product_id: uuid.UUID, db: AsyncSession = Depends(get_db)):
    repo = ProductRepository(db)
    product = await repo.get_by_id(product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Product not found")
    history = await repo.get_price_history(product_id)
    return [{"price": h.price, "recorded_at": h.recorded_at} for h in history]
