"""Search history and recently-viewed-products models."""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.session import Base
from app.models.mixins import UUIDPKMixin


class SearchHistory(Base, UUIDPKMixin):
    """A record of every search query a user (or anonymous session) has run."""

    __tablename__ = "search_history"

    user_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True
    )
    session_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True, index=True)

    query: Mapped[str] = mapped_column(String(500), nullable=False)
    filters_applied: Mapped[Optional[str]] = mapped_column(String(1000), nullable=True)  # JSON string
    result_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    searched_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default="now()", nullable=False
    )

    user: Mapped[Optional["User"]] = relationship(back_populates="search_history")


class ViewedProduct(Base, UUIDPKMixin):
    """Tracks which products a user has opened, for history + recommendations."""

    __tablename__ = "viewed_products"

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    viewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default="now()", nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="viewed_products")
    product: Mapped["Product"] = relationship()
