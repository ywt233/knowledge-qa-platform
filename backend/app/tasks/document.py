"""文档处理异步任务"""
import asyncio
from loguru import logger
from app.tasks.celery_app import celery_app
from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.services.document_processing.pipeline import document_pipeline
from app.models.document import Document, DocumentChunk


@celery_app.task(bind=True, name="parse_document", max_retries=2, default_retry_delay=60)
def parse_document(self, document_id: int, file_path: str, file_type: str, document_name: str = "", collection: str = "kb_default"):
    logger.info(f"[Task] doc_id={document_id}")
    try:
        asyncio.run(_process_and_update(document_id, file_path, file_type, document_name, collection))
    except Exception as e:
        logger.error(f"[Task] failed doc_id={document_id}: {e}")
        asyncio.run(_update_db(document_id, {"status": "failed", "chunk_count": 0, "vector_ids": [], "error": str(e)}))
        raise self.retry(exc=e)


async def _process_and_update(document_id, file_path, file_type, document_name, collection):
    from app.services.retrieval.vector_db import vector_db
    from app.services.embedding.embedding import embedding_service
    dim = embedding_service.dimension
    await vector_db.create_collection(collection, dim)
    result = await document_pipeline.process(document_id, file_path, file_type, collection, document_name)
    logger.info(f"[Task] done doc_id={document_id} chunks={result['chunk_count']}")
    async with AsyncSessionLocal() as db:
        try:
            doc = await db.get(Document, document_id)
            if doc is None: return
            doc.status = result["status"]
            doc.chunk_count = result.get("chunk_count", 0)
            if result.get("error"): doc.error_message = result["error"]
            for i, vid in enumerate(result.get("vector_ids", [])):
                db.add(DocumentChunk(document_id=document_id, chunk_index=i, content="", vector_id=vid))
            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"DB update failed: {e}")


async def _update_db(document_id: int, result: dict):
    async with AsyncSessionLocal() as db:
        try:
            doc = await db.get(Document, document_id)
            if doc is None: return
            doc.status = result["status"]
            doc.chunk_count = result.get("chunk_count", 0)
            if result.get("error"): doc.error_message = result["error"]
            await db.commit()
        except Exception as e:
            await db.rollback()
            logger.error(f"DB update failed: {e}")
