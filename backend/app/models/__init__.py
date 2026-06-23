"""
数据库模型
"""
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from app.core.config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    echo=settings.DEBUG,
)

SessionLocal = async_sessionmaker(engine, expire_on_commit=False)

# 导入所有模型，确保 Alembic 可以检测
from app.models.user import User
from app.models.document import Document, DocumentChunk
from app.models.knowledge_base import KnowledgeBase, KBDocument
from app.models.chat import Conversation, Message
from app.models.system import AuditLog, SystemConfig

__all__ = [
    "User", "Document", "DocumentChunk",
    "KnowledgeBase", "KBDocument",
    "Conversation", "Message",
    "AuditLog", "SystemConfig",
]
