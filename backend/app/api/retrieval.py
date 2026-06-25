"""检索 API"""
import time
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.core.dependencies import require_auth
from app.schemas.common import APIResponse
from app.services.retrieval.vector_db import vector_db
from app.services.embedding.embedding import embedding_service

router = APIRouter()


@router.post("/search")
async def search(body: dict, db: AsyncSession = Depends(get_db), _user: dict = Depends(require_auth)):
    query = body.get("query", "").strip()
    if not query: raise HTTPException(400, detail="查询内容不能为空")
    top_k = min(body.get("top_k", 5), 50)
    kb_id = body.get("knowledge_base_id")
    collection = "kb_default_知识库问答平台"
    if kb_id:
        from app.models.knowledge_base import KnowledgeBase
        kb = await db.get(KnowledgeBase, kb_id)
        if kb: collection = kb.collection_name
    t0 = time.time()
    qv = await embedding_service.embed_query(query)
    results = await vector_db.search(collection=collection, query_vector=qv, top_k=top_k)
    took = int((time.time() - t0) * 1000)
    return APIResponse(data={
        "results": [{"id": r["id"], "score": round(r["score"], 4),
                      "content": r.get("metadata", {}).get("content", "")[:500],
                      "metadata": {k: v for k, v in r.get("metadata", {}).items() if k != "content"}}
                     for r in results],
        "took_ms": took,
    })
