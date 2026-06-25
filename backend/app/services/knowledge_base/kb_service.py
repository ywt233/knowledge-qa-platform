"""知识库管理服务"""
import uuid
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.knowledge_base import KnowledgeBase, KBDocument
from app.models.document import Document
from app.services.retrieval.vector_db import vector_db
from app.services.embedding.embedding import embedding_service


class KnowledgeBaseService:

    async def create(self, db: AsyncSession, *, name: str, description: str,
                     embedding_model: str, is_public: bool, created_by: int) -> KnowledgeBase:
        collection_name = f"kb_{uuid.uuid4().hex[:12]}"
        dim = embedding_service.dimension if embedding_service._model else 1024
        await vector_db.create_collection(collection_name, dim)

        kb = KnowledgeBase(name=name, description=description,
                           collection_name=collection_name, embedding_model=embedding_model,
                           is_public=is_public, created_by=created_by)
        db.add(kb)
        await db.flush()
        await db.refresh(kb)
        return kb

    async def get(self, db: AsyncSession, kb_id: int, user_id: int, is_admin: bool):
        kb = await db.get(KnowledgeBase, kb_id)
        if kb is None or (not kb.is_public and not is_admin and kb.created_by != user_id):
            return None
        return kb

    async def update(self, db: AsyncSession, kb_id: int, **kwargs):
        kb = await db.get(KnowledgeBase, kb_id)
        if kb is None: return None
        for k, v in kwargs.items():
            if v is not None: setattr(kb, k, v)
        await db.flush()
        await db.refresh(kb)
        return kb

    async def delete(self, db: AsyncSession, kb_id: int) -> bool:
        kb = await db.get(KnowledgeBase, kb_id)
        if kb is None: return False
        try:
            await vector_db.delete_collection(kb.collection_name)
        except Exception:
            pass
        await db.execute(delete(KBDocument).where(KBDocument.kb_id == kb_id))
        await db.delete(kb)
        await db.flush()
        return True

    async def add_documents(self, db: AsyncSession, kb_id: int, document_ids: list[int]) -> dict:
        kb = await db.get(KnowledgeBase, kb_id)
        if kb is None: raise ValueError("知识库不存在")
        added, skipped = 0, 0
        for doc_id in document_ids:
            existing = await db.execute(
                select(KBDocument).where(KBDocument.kb_id == kb_id, KBDocument.document_id == doc_id)
            )
            if existing.scalar_one_or_none():
                skipped += 1
                continue
            doc = await db.get(Document, doc_id)
            if doc is None or doc.status.value != "parsed":
                continue
            db.add(KBDocument(kb_id=kb_id, document_id=doc_id))
            added += 1
        kb.doc_count += added
        await db.flush()
        return {"added": added, "skipped": skipped}

    async def remove_document(self, db: AsyncSession, kb_id: int, document_id: int) -> bool:
        r = await db.execute(
            select(KBDocument).where(KBDocument.kb_id == kb_id, KBDocument.document_id == document_id)
        )
        kd = r.scalar_one_or_none()
        if kd is None: return False
        await db.delete(kd)
        kb = await db.get(KnowledgeBase, kb_id)
        if kb and kb.doc_count > 0: kb.doc_count -= 1
        await db.flush()
        return True


kb_service = KnowledgeBaseService()
