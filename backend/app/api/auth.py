"""
认证 API
"""
from fastapi import APIRouter

router = APIRouter()


@router.post("/login")
async def login():
    """用户登录"""
    pass


@router.post("/logout")
async def logout():
    """用户登出"""
    pass


@router.get("/me")
async def get_current_user_info():
    """获取当前用户信息"""
    pass
