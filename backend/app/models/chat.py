"""
对话模型
"""
from datetime import datetime
from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class Conversation(Base):
    __tablename__ = "conversations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    user_id: Mapped[int] = mapped_column(nullable=False, index=True)
    kb_id: Mapped[int] = mapped_column(nullable=True)           # 关联知识库
    model_name: Mapped[str] = mapped_column(String(50), nullable=True)
    message_count: Mapped[int] = mapped_column(default=0)
    is_deleted: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    conversation_id: Mapped[int] = mapped_column(nullable=False, index=True)
    role: Mapped[str] = mapped_column(String(20), nullable=False)  # user | assistant | system
    content: Mapped[str] = mapped_column(Text, nullable=False)
    references_: Mapped[str] = mapped_column(Text, nullable=True)   # JSON: 引用来源
    token_usage: Mapped[str] = mapped_column(Text, nullable=True)   # JSON: token 用量
    feedback: Mapped[str] = mapped_column(String(20), nullable=True) # like | dislike | null
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
