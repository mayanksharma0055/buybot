"""Product comparison endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database.session import get_db
from app.schemas.product import ComparisonRequest, ComparisonResponse, ProductResponse
from app.services.comparison_service import ComparisonService

router = APIRouter(prefix="/compare", tags=["Comparison"])


@router.post("", response_model=ComparisonResponse)
async def compare_products(
    data: ComparisonRequest, db: AsyncSession = Depends(get_db)
) -> ComparisonResponse:
    result = await ComparisonService(db).compare(data.product_ids)
    return ComparisonResponse(
        products=[ProductResponse.model_validate(p) for p in result["products"]],
        best_value_id=result["best_value_id"],
        lowest_price_id=result["lowest_price_id"],
        highest_rating_id=result["highest_rating_id"],
    )
