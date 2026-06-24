"""API 路由聚合"""
from fastapi import APIRouter
from app.api.auth import router as auth_router
from app.api.users import router as users_router
from app.api.chat import router as chat_router
from app.api.document import router as document_router
from app.api.knowledge_base import router as kb_router
from app.api.system import router as system_router
from app.api.retrieval import router as retrieval_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(users_router, prefix="/users", tags=["用户管理"])
api_router.include_router(chat_router, prefix="/chat", tags=["对话"])
api_router.include_router(document_router, prefix="/documents", tags=["文档"])
api_router.include_router(kb_router, prefix="/knowledge-bases", tags=["知识库"])
api_router.include_router(system_router, prefix="/system", tags=["系统"])
api_router.include_router(retrieval_router, prefix="/retrieval", tags=["检索"])
