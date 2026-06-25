"""混合检索：向量 + BM25 → RRF 融合"""
from app.services.retrieval.vector_db import vector_db
from app.services.embedding.embedding import embedding_service
from app.services.retrieval.bm25 import bm25_service


class HybridSearchService:
    """混合检索引擎 — RRF (Reciprocal Rank Fusion)"""

    async def search(
        self, query: str, collection: str, top_k: int = 10, k: int = 60,
    ) -> list[dict]:
        # ① 向量检索
        qv = await embedding_service.embed_query(query)
        vector_results = await vector_db.search(collection=collection, query_vector=qv, top_k=top_k * 2)

        # ② BM25 关键词检索
        keyword_results = bm25_service.search(collection=collection, query=query, top_k=top_k)

        # ③ RRF 融合
        merged = self._rrf(vector_results, keyword_results, k=k)

        return merged[:top_k]

    def _rrf(self, list_a: list[dict], list_b: list[dict], k: int = 60) -> list[dict]:
        scores: dict[str, dict] = {}

        for rank, item in enumerate(list_a, start=1):
            doc_id = item["id"]
            scores[doc_id] = {
                "id": doc_id, "metadata": item.get("metadata", {}),
                "score": 1.0 / (k + rank), "sources": 1,
            }

        for rank, item in enumerate(list_b, start=1):
            doc_id = item["id"]
            rrf = 1.0 / (k + rank)
            if doc_id in scores:
                scores[doc_id]["score"] += rrf
                scores[doc_id]["sources"] += 1
            else:
                scores[doc_id] = {
                    "id": doc_id, "metadata": item.get("metadata", {}),
                    "score": rrf, "sources": 1,
                }

        # 双路命中加权优先
        merged = sorted(scores.values(), key=lambda x: (x["sources"], x["score"]), reverse=True)
        return merged


hybrid_search = HybridSearchService()
