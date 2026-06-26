"""系统管理 API"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.dependencies import require_admin
from app.models.document import Document
from app.models.chat import Message
from app.models.user import User
from app.models.system import AuditLog, SystemConfig
from app.schemas.common import APIResponse

router = APIRouter()


@router.get("/stats")
async def get_stats(db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin)):
    today = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)

    # 文档统计（仅统计已关联知识库的文档）
    from app.models.knowledge_base import KBDocument
    doc_in_kb = (await db.execute(
        select(func.count(func.distinct(KBDocument.document_id)))
    )).scalar() or 0
    doc_parsed = (await db.execute(
        select(func.count(func.distinct(KBDocument.document_id)))
        .join(Document, KBDocument.document_id == Document.id)
        .where(Document.status == "parsed")
    )).scalar() or 0

    # 用户统计
    user_total = (await db.execute(select(func.count(User.id)))).scalar() or 0
    user_active = (await db.execute(
        select(func.count(User.id)).where(User.last_login >= today)
    )).scalar() or 0

    # 查询统计
    msg_total = (await db.execute(select(func.count(Message.id)))).scalar() or 0
    msg_today = (await db.execute(
        select(func.count(Message.id)).where(Message.created_at >= today)
    )).scalar() or 0

    # 知识库统计
    from app.models.knowledge_base import KnowledgeBase
    kb_total = (await db.execute(select(func.count(KnowledgeBase.id)))).scalar() or 0

    return APIResponse(data={
        "documents": {"total": doc_in_kb, "parsed": doc_parsed},
        "users": {"total": user_total, "active_today": user_active},
        "queries": {"total": msg_total, "today": msg_today},
        "knowledge_bases": {"total": kb_total},
    })


@router.get("/audit-logs")
async def get_audit_logs(
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=100),
    user_id: int = Query(None), action: str = Query(None),
    date_from: str = Query(None), date_to: str = Query(None),
    db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin),
):
    q = select(AuditLog)
    if user_id: q = q.where(AuditLog.user_id == user_id)
    if action: q = q.where(AuditLog.action == action)
    if date_from: q = q.where(AuditLog.created_at >= datetime.fromisoformat(date_from))
    if date_to: q = q.where(AuditLog.created_at <= datetime.fromisoformat(date_to + "T23:59:59"))

    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar()
    result = await db.execute(
        q.order_by(AuditLog.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    )
    items = [{"id": r.id, "user_id": r.user_id, "username": r.username,
              "action": r.action, "resource": r.resource, "detail": r.detail,
              "ip_address": r.ip_address, "created_at": r.created_at.isoformat()}
             for r in result.scalars().all()]
    return APIResponse(data={"items": items, "total": total, "page": page, "page_size": page_size})


@router.get("/configs")
async def get_configs(db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin)):
    result = await db.execute(select(SystemConfig))
    configs = result.scalars().all()
    return APIResponse(data={"items": [
        {"key": c.key, "value": c.value, "description": c.description} for c in configs
    ]})


@router.put("/configs/{key}")
async def update_config(key: str, body: dict, db: AsyncSession = Depends(get_db), _admin: dict = Depends(require_admin)):
    result = await db.execute(select(SystemConfig).where(SystemConfig.key == key))
    config = result.scalar_one_or_none()
    if config is None:
        raise HTTPException(404, detail="配置项不存在")
    config.value = body.get("value", "")
    await db.commit()
    return APIResponse(message="配置已更新")
