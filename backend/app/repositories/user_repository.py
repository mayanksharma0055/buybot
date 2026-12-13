"""Data access layer for User records. Keeps raw SQLAlchemy queries out of services."""

import uuid
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserSignupRequest, UserUpdateRequest


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    async def get_by_reset_token(self, token: str) -> Optional[User]:
        result = await self.db.execute(select(User).where(User.reset_token == token))
        return result.scalar_one_or_none()

    async def create(self, data: UserSignupRequest, hashed_password: str) -> User:
        user = User(
            full_name=data.full_name.strip(),
            email=data.email.lower(),
            hashed_password=hashed_password,
        )
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user: User, data: UserUpdateRequest) -> User:
        update_fields = data.model_dump(exclude_unset=True)
        for field, value in update_fields.items():
            setattr(user, field, value)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def set_password(self, user: User, hashed_password: str) -> None:
        user.hashed_password = hashed_password
        user.reset_token = None
        user.reset_token_expires_at = None
        await self.db.flush()

    async def set_reset_token(self, user: User, token: str, expires_at: datetime) -> None:
        user.reset_token = token
        user.reset_token_expires_at = expires_at
        await self.db.flush()

    async def record_login(self, user: User) -> None:
        user.last_login_at = datetime.now(timezone.utc)
        await self.db.flush()

    async def list_all(self, offset: int = 0, limit: int = 20) -> tuple[list[User], int]:
        result = await self.db.execute(select(User).offset(offset).limit(limit))
        users = list(result.scalars().all())
        count_result = await self.db.execute(select(func.count()).select_from(User))
        total = count_result.scalar_one()
        return users, total
