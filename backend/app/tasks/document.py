"""文档处理异步任务"""
import asyncio
from loguru import logger
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from app.tasks.celery_app import celery_app
from app.core.config import settings

# 同步引擎（仅用于 Celery task 中更新 DB）
_sync_url = f"mysql+pymysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
_sync_engine = create_engine(_sync_url, pool_pre_ping=True)


@celery_app.task(bind=True, name="parse_document", max_retries=2, default_retry_delay=60)
def parse_document(self, document_id: int, file_path: str, file_type: str, document_name: str = "", collection: str = "kb_default"):
    logger.info(f"[Task] doc_id={document_id}")
    try:
        result = asyncio.run(_process(document_id, file_path, file_type, document_name, collection))
        _update_db(document_id, result)
        logger.info(f"[Task] done doc_id={document_id} chunks={result['chunk_count']}")
        return result
    except Exception as e:
        logger.error(f"[Task] failed doc_id={document_id}: {e}")
        _update_db(document_id, {"status": "failed", "chunk_count": 0, "vector_ids": [], "error": str(e)})
        raise self.retry(exc=e)


async def _process(document_id, file_path, file_type, document_name, collection):
    from app.services.retrieval.vector_db import vector_db
    from app.services.embedding.embedding import embedding_service
    dim = embedding_service.dimension
    await vector_db.create_collection(collection, dim)
    from app.services.document_processing.pipeline import document_pipeline
    return await document_pipeline.process(document_id, file_path, file_type, collection, document_name)


def _update_db(document_id: int, result: dict):
    from app.models.document import Document, DocumentChunk
    with Session(_sync_engine) as db:
        try:
            doc = db.get(Document, document_id)
            if doc is None: return
            doc.status = result["status"]
            doc.chunk_count = result.get("chunk_count", 0)
            if result.get("error"): doc.error_message = result["error"]
            for i, vid in enumerate(result.get("vector_ids", [])):
                db.add(DocumentChunk(document_id=document_id, chunk_index=i, content="", vector_id=vid))
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"DB update failed: {e}")
