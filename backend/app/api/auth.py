"""认证 API"""
import json
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.dependencies import require_auth
from app.core.config import settings
from app.core.security import hash_password, create_access_token, verify_password
from app.models.user import User
from app.schemas.user import UserLogin, UserCreate, PasswordChange, UserResponse, TokenResponse
from app.schemas.common import APIResponse
from app.services.user.auth_service import auth_service
from app.services.audit import audit_service
import redis as _redis
_lock_redis = _redis.Redis(host=settings.REDIS_HOST, port=settings.REDIS_PORT, decode_responses=True)

router = APIRouter()


@router.post("/login")
async def login(data: UserLogin, db: AsyncSession = Depends(get_db)):
    user = (await db.execute(select(User).where(User.username == data.username))).scalar_one_or_none()

    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")

    if not verify_password(data.password, user.hashed_password):
        key = f"login_fail:{data.username}"
        fails = _lock_redis.incr(key); _lock_redis.expire(key, 900)
        if fails >= 5:
            raise HTTPException(status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail=f"登录失败{fails}次，账号已锁定15分钟")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"用户名或密码错误（{fails}/5）")

    user.last_login = datetime.now(timezone.utc)
    await db.flush(); await db.refresh(user)

    _lock_redis.delete(f"login_fail:{data.username}")
    token = create_access_token(str(user.id),
        extra_claims={"username": user.username, "role": user.role})

    asyncio.create_task(audit_service.log(user.id, user.username, "login", "系统登录",
        detail=json.dumps({"ip": "127.0.0.1"}, ensure_ascii=False)))

    return APIResponse(data=TokenResponse(
        access_token=token, expires_in=3600,
        user=UserResponse.model_validate(user),
    ).model_dump(), message="登录成功")


@router.post("/register")
async def register(data: UserCreate, db: AsyncSession = Depends(get_db)):
    try:
        user = await auth_service.register(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return APIResponse(code=201, data=UserResponse.model_validate(user).model_dump(), message="注册成功")


@router.get("/me")
async def get_me(user: dict = Depends(require_auth), db: AsyncSession = Depends(get_db)):
    u = await db.get(User, int(user["user_id"]))
    return APIResponse(data=UserResponse.model_validate(u).model_dump())


@router.put("/password")
async def change_password(data: PasswordChange, user: dict = Depends(require_auth), db: AsyncSession = Depends(get_db)):
    if not await auth_service.change_password(db, int(user["user_id"]), data.old_password, data.new_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="原密码错误")
    return APIResponse(message="密码修改成功")


@router.post("/logout")
async def logout():
    return APIResponse(message="已登出")
