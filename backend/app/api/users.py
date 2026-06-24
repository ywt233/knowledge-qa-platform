"""用户管理 API（管理员）"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.schemas.common import APIResponse
from app.services.user.auth_service import auth_service

router = APIRouter()


@router.get("/")
async def list_users(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    role: str = Query(None), is_active: bool = Query(None), keyword: str = Query(None),
    db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin),
):
    query = select(User)
    if role: query = query.where(User.role == role)
    if is_active is not None: query = query.where(User.is_active == is_active)
    if keyword:
        q = f"%{keyword}%"
        query = query.where((User.username.contains(q)) | (User.email.contains(q)) | (User.display_name.contains(q)))
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    result = await db.execute(query.offset((page - 1) * page_size).limit(page_size).order_by(User.id))
    items = [UserResponse.model_validate(u).model_dump() for u in result.scalars().all()]
    return APIResponse(data={"items": items, "total": total, "page": page, "page_size": page_size})


@router.post("/")
async def create_user(data: UserCreate, db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin)):
    try:
        user = await auth_service.register(db, data)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))
    return APIResponse(code=201, data=UserResponse.model_validate(user).model_dump(), message="创建成功")


@router.put("/{user_id}")
async def update_user(user_id: int, data: UserUpdate, db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin)):
    user = await db.get(User, user_id)
    if user is None: raise HTTPException(status_code=404, detail="用户不存在")
    for k, v in data.model_dump(exclude_unset=True).items():
        setattr(user, k, v)
    await db.flush(); await db.refresh(user)
    return APIResponse(data=UserResponse.model_validate(user).model_dump(), message="更新成功")
