"""
混合检索服务 - 向量检索 + BM25 关键词 + Reranker 重排序
"""
from app.core.config import settings
from app.services.embedding.embedding import embedding_service
from app.services.retrieval.vector_db import vector_db
from app.services.reranker.reranker import reranker_service


class HybridSearchService:
    """混合检索引擎"""

    def __init__(self):
        self.vector_weight = settings.HYBRID_SEARCH_WEIGHT  # 向量检索权重
        self.bm25_weight = 1 - self.vector_weight           # 关键词检索权重

    async def search(
        self,
        query: str,
        collection: str,
        top_k: int = settings.RETRIEVAL_TOP_K,
        rerank_top_k: int = settings.RERANK_TOP_K,
        filter_: dict = None,
    ) -> list[dict]:
        """
        混合检索流程：
        1. 向量语义检索 → top_k * 2 候选
        2. BM25 关键词检索 → top_k 候选
        3. 融合排序 (加权得分)
        4. Reranker 精排 → rerank_top_k
        """
        # Step 1: 向量检索
        query_vector = await embedding_service.embed_query(query)
        vector_results = await vector_db.search(
            collection=collection,
            query_vector=query_vector,
            top_k=top_k * 2,
            filter_=filter_,
        )

        # Step 2: BM25 关键词检索 (TODO: 集成 Elasticsearch)
        keyword_results = await self._keyword_search(query, collection, top_k, filter_)

        # Step 3: 融合排序
        merged = self._merge_results(vector_results, keyword_results)

        # Step 4: Reranker 精排
        if reranker_service:
            merged = await reranker_service.rerank(
                query=query,
                candidates=merged,
                top_k=rerank_top_k,
            )

        return merged[:rerank_top_k]

    async def _keyword_search(self, query: str, collection: str, top_k: int, filter_: dict) -> list[dict]:
        """BM25 关键词检索"""
        # TODO: 集成 Elasticsearch BM25
        return []

    def _merge_results(self, vector_results: list[dict], keyword_results: list[dict]) -> list[dict]:
        """加权融合两个结果集"""
        scores = {}

        for r in vector_results:
            scores[r["id"]] = {
                "score": r["score"] * self.vector_weight,
                "metadata": r.get("metadata", {}),
                "id": r["id"],
            }

        for r in keyword_results:
            kw_score = r.get("score", 0.5) * self.bm25_weight
            if r["id"] in scores:
                scores[r["id"]]["score"] += kw_score
            else:
                scores[r["id"]] = {
                    "score": kw_score,
                    "metadata": r.get("metadata", {}),
                    "id": r["id"],
                }

        merged = sorted(scores.values(), key=lambda x: x["score"], reverse=True)
        return merged


hybrid_search = HybridSearchService()
