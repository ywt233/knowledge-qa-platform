"""文档管理 API"""
import os, uuid
from pathlib import Path
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException, Query
from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import require_auth
from app.models.document import Document, DocumentChunk
from app.models.knowledge_base import KBDocument
from app.schemas.common import APIResponse

router = APIRouter()
UPLOAD_DIR = Path("data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload(file: UploadFile = File(...), knowledge_base_id: int = Form(None),
                 db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(400, detail=f"不支持的文件类型: {ext}")
    content = await file.read()
    if len(content) > settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024:
        raise HTTPException(413, detail=f"文件超过 {settings.MAX_UPLOAD_SIZE_MB}MB")
    unique = f"{uuid.uuid4().hex}{ext}"
    fp = UPLOAD_DIR / unique
    with open(fp, "wb") as f: f.write(content)

    doc = Document(filename=unique, original_name=file.filename, file_type=ext,
                   file_size=len(content), file_path=str(fp), uploader_id=int(user["user_id"]))
    db.add(doc); await db.flush(); await db.refresh(doc)

    collection = "kb_default"
    if knowledge_base_id:
        db.add(KBDocument(kb_id=knowledge_base_id, document_id=doc.id))
        from app.models.knowledge_base import KnowledgeBase
        kb = await db.get(KnowledgeBase, knowledge_base_id)
        if kb: collection = kb.collection_name
    await db.commit()

    try:
        from app.tasks.document import parse_document
        parse_document.delay(document_id=doc.id, file_path=str(fp), file_type=ext, document_name=doc.original_name, collection=collection)
    except Exception:
        doc.status = "failed"
        doc.error_message = "任务队列不可用，请检查 Redis 是否启动"
        await db.commit()

    import asyncio as _a
    from app.services.audit import audit_service as _as
    _a.create_task(_as.log(int(user["user_id"]), user.get("username"), "upload", doc.original_name))
    return APIResponse(code=201, data={"id": doc.id, "original_name": doc.original_name, "file_type": doc.file_type,
                                        "file_size": doc.file_size, "status": doc.status,
                                        "created_at": doc.created_at.isoformat()}, message="上传成功，后台解析中")


@router.get("/")
async def list_docs(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
                    status: str = Query(None), file_type: str = Query(None), keyword: str = Query(None),
                    knowledge_base_id: int = Query(None),
                    db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    q = select(Document)
    if status: q = q.where(Document.status == status)
    if file_type: q = q.where(Document.file_type == file_type)
    if keyword: q = q.where(Document.original_name.contains(keyword))
    if knowledge_base_id:
        q = q.join(KBDocument, Document.id == KBDocument.document_id)\
             .where(KBDocument.kb_id == knowledge_base_id)
    if user.get("role") != "admin": q = q.where(Document.uploader_id == int(user["user_id"]))
    total = (await db.execute(select(func.count()).select_from(q.subquery()))).scalar()
    result = await db.execute(q.order_by(Document.created_at.desc()).offset((page - 1) * page_size).limit(page_size))
    items = [{"id": d.id, "original_name": d.original_name, "file_type": d.file_type, "file_size": d.file_size,
              "status": d.status, "chunk_count": d.chunk_count, "created_at": d.created_at.isoformat()}
             for d in result.scalars().all()]
    return APIResponse(data={"items": items, "total": total, "page": page, "page_size": page_size})


@router.get("/{document_id}")
async def get_doc(document_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    doc = await db.get(Document, document_id)
    if doc is None: raise HTTPException(404, detail="文档不存在")
    chunk_r = await db.execute(select(DocumentChunk).where(DocumentChunk.document_id == document_id).limit(10))
    kb_r = await db.execute(select(KBDocument.kb_id).where(KBDocument.document_id == document_id))
    return APIResponse(data={"id": doc.id, "original_name": doc.original_name, "filename": doc.filename,
                              "file_type": doc.file_type, "file_size": doc.file_size, "status": doc.status,
                              "chunk_count": doc.chunk_count, "error_message": doc.error_message,
                              "kb_ids": [r[0] for r in kb_r.all()],
                              "chunks": [{"chunk_index": c.chunk_index, "vector_id": c.vector_id} for c in chunk_r.scalars().all()],
                              "created_at": doc.created_at.isoformat()})


@router.delete("/{document_id}")
async def delete_doc(document_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    doc = await db.get(Document, document_id)
    if doc is None: raise HTTPException(404, detail="文档不存在")
    if user["role"] != "admin" and doc.uploader_id != int(user["user_id"]):
        raise HTTPException(403, detail="无权删除")
    try: os.remove(doc.file_path)
    except FileNotFoundError: pass
    await db.execute(delete(DocumentChunk).where(DocumentChunk.document_id == document_id))
    await db.execute(delete(KBDocument).where(KBDocument.document_id == document_id))
    await db.delete(doc); await db.commit()
    import asyncio as _a; from app.services.audit import audit_service as _as
    _a.create_task(_as.log(int(user["user_id"]), user.get("username"), "delete", doc.original_name))
    return APIResponse(message="删除成功")


@router.post("/{document_id}/reparse")
async def reparse_doc(document_id: int, db: AsyncSession = Depends(get_db), user: dict = Depends(require_auth)):
    doc = await db.get(Document, document_id)
    if doc is None: raise HTTPException(404, detail="文档不存在")
    try:
        from app.tasks.document import parse_document
        doc.status = "parsing"; doc.chunk_count = 0
        await db.commit()
        parse_document.delay(document_id=doc.id, file_path=doc.file_path, file_type=doc.file_type, document_name=doc.original_name)
    except Exception:
        doc.status = "failed"; doc.error_message = "任务队列不可用"
        await db.commit()
    return APIResponse(message="已提交重解析任务")
