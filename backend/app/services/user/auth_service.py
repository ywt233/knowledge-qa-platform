"""认证服务"""
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token
from app.models.user import User
from app.schemas.user import UserCreate


class AuthService:

    async def authenticate(self, db: AsyncSession, username: str, password: str) -> tuple:
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if user is None or not verify_password(password, user.hashed_password) or not user.is_active:
            return None, None
        user.last_login = datetime.now(timezone.utc)
        await db.flush()
        await db.refresh(user)
        token = create_access_token(
            subject=str(user.id),
            extra_claims={"username": user.username, "role": user.role},
        )
        return user, token

    async def register(self, db: AsyncSession, data: UserCreate) -> User:
        for field, value in [("username", data.username), ("email", data.email)]:
            r = await db.execute(select(User).where(getattr(User, field) == value))
            if r.scalar_one_or_none():
                raise ValueError(f"{field} 已存在")
        user = User(
            username=data.username, email=data.email,
            display_name=data.display_name, role=data.role,
            hashed_password=hash_password(data.password),
        )
        db.add(user)
        await db.flush()
        await db.refresh(user)
        return user

    async def change_password(self, db: AsyncSession, user_id: int, old: str, new: str) -> bool:
        user = await db.get(User, user_id)
        if user is None or not verify_password(old, user.hashed_password):
            return False
        user.hashed_password = hash_password(new)
        await db.flush()
        return True


auth_service = AuthService()
