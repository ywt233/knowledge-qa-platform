"""知识库管理 API"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_auth, require_admin
from app.models.knowledge_base import KnowledgeBase, KBDocument
from app.schemas.common import APIResponse
from app.services.knowledge_base.kb_service import kb_service

router = APIRouter()


@router.post("/")
async def create(body: dict, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    if not body.get("name", "").strip():
        raise HTTPException(400, detail="知识库名称不能为空")
    kb = await kb_service.create(db, name=body["name"].strip(), description=body.get("description", ""),
        embedding_model=body.get("embedding_model", "BAAI/bge-m3"), is_public=body.get("is_public", False),
        created_by=int(user["user_id"]))
    import asyncio as _a; from app.services.audit import audit_service as _as
    _a.create_task(_as.log(int(user["user_id"]), user.get("username"), "create_kb", kb.name))
    return APIResponse(code=201, data=_kb_dict(kb), message="知识库创建成功")


@router.get("/")
async def list_kb(db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    is_admin = user.get("role") == "admin"
    if is_admin:
        q = select(KnowledgeBase)
    else:
        q = select(KnowledgeBase).where(
            (KnowledgeBase.is_public == True) | (KnowledgeBase.created_by == int(user["user_id"]))
        )
    result = await db.execute(q.order_by(KnowledgeBase.created_at.desc()))
    kbs = result.scalars().all()
    # 动态查每个KB的实际文档数
    items = []
    for k in kbs:
        cnt = (await db.execute(select(func.count()).where(KBDocument.kb_id == k.id))).scalar() or 0
        items.append({**_kb_dict(k), "doc_count": cnt})
    return APIResponse(data={"items": items, "total": len(kbs)})


@router.get("/{kb_id}")
async def get_kb(kb_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    kb = await kb_service.get(db, kb_id, int(user["user_id"]), user.get("role") == "admin")
    if kb is None: raise HTTPException(404, detail="知识库不存在或无权限访问")
    docs_r = await db.execute(
        select(KBDocument).where(KBDocument.kb_id == kb_id).order_by(KBDocument.added_at.desc())
    )
    doc_ids = [r.document_id for r in docs_r.scalars().all()]
    return APIResponse(data={**_kb_dict(kb), "document_ids": doc_ids, "doc_count": len(doc_ids)})


@router.put("/{kb_id}")
async def update_kb(kb_id: int, body: dict, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    kb = await kb_service.get(db, kb_id, int(user["user_id"]), user.get("role") == "admin")
    if kb is None: raise HTTPException(404, detail="知识库不存在或无权限")
    kb = await kb_service.update(db, kb_id, name=body.get("name"), description=body.get("description"),
                                  is_public=body.get("is_public"))
    return APIResponse(data=_kb_dict(kb), message="更新成功")


@router.delete("/{kb_id}")
async def delete_kb(kb_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    kb = await kb_service.get(db, kb_id, int(user["user_id"]), user.get("role") == "admin")
    if kb is None: raise HTTPException(404, detail="知识库不存在或无权限")
    name = kb.name
    await kb_service.delete(db, kb_id)
    import asyncio as _a; from app.services.audit import audit_service as _as
    _a.create_task(_as.log(int(user["user_id"]), user.get("username"), "delete_kb", name))
    return APIResponse(message="知识库已删除")


@router.post("/{kb_id}/documents")
async def add_docs(kb_id: int, body: dict, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    kb = await kb_service.get(db, kb_id, int(user["user_id"]), user.get("role") == "admin")
    if kb is None: raise HTTPException(404, detail="知识库不存在或无权限")
    try:
        result = await kb_service.add_documents(db, kb_id, body["document_ids"])
    except ValueError as e:
        raise HTTPException(400, detail=str(e))
    return APIResponse(data=result, message=f"成功添加 {result['added']} 个，跳过 {result['skipped']} 个")


@router.delete("/{kb_id}/documents/{document_id}")
async def remove_doc(kb_id: int, document_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    kb = await kb_service.get(db, kb_id, int(user["user_id"]), user.get("role") == "admin")
    if kb is None: raise HTTPException(404, detail="知识库不存在或无权限")
    ok = await kb_service.remove_document(db, kb_id, document_id)
    if not ok: raise HTTPException(404, detail="文档不在该知识库中")
    # 返回最新的 KB 文档列表
    from sqlalchemy import select as s
    docs_r = await db.execute(s(KBDocument.document_id).where(KBDocument.kb_id == kb_id))
    return APIResponse(data={"doc_ids": [r[0] for r in docs_r.all()]}, message="已移除")


def _kb_dict(kb: KnowledgeBase) -> dict:
    return {
        "id": kb.id, "name": kb.name, "description": kb.description,
        "collection_name": kb.collection_name, "embedding_model": kb.embedding_model,
        "is_public": kb.is_public, "doc_count": kb.doc_count, "chunk_count": kb.chunk_count,
        "created_by": kb.created_by, "created_at": kb.created_at.isoformat(),
        "updated_at": kb.updated_at.isoformat(),
    }
