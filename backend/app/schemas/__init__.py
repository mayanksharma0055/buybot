"""Convenience re-exports for schema modules."""

from app.schemas.common import (
    ErrorDetail,
    ErrorResponse,
    MessageResponse,
    PaginatedResponse,
    PaginationParams,
)
from app.schemas.product import (
    ComparisonRequest,
    ComparisonResponse,
    ProductBase,
    ProductCreate,
    ProductFilterParams,
    ProductResponse,
    ProductSummary,
)
from app.schemas.user import (
    ChangePasswordRequest,
    ForgotPasswordRequest,
    RefreshTokenRequest,
    ResetPasswordRequest,
    TokenResponse,
    UserLoginRequest,
    UserResponse,
    UserSignupRequest,
    UserStatsResponse,
    UserUpdateRequest,
)
from app.schemas.misc import (
    ChatMessageRequest,
    ChatMessageResponse,
    DashboardResponse,
    PriceAlertCreateRequest,
    PriceAlertResponse,
    SearchHistoryResponse,
    ViewedProductResponse,
    WishlistAddRequest,
    WishlistItemResponse,
)
