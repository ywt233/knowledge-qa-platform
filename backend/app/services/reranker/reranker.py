"""Reranker 精排服务"""
from loguru import logger
from FlagEmbedding import FlagReranker
from app.core.config import settings


class RerankerService:
    def __init__(self):
        self._model = None
        self._available = False

    @property
    def model(self):
        if self._model is None:
            try:
                self._model = FlagReranker(settings.RERANKER_MODEL, use_fp16=settings.RERANKER_DEVICE == "cuda")
                self._available = True
                logger.info(f"Reranker loaded from {settings.RERANKER_MODEL}")
            except Exception as e:
                logger.warning(f"Reranker load failed: {e}")
                self._available = False
        return self._model

    async def rerank(self, query: str, candidates: list[dict], top_k: int = 5) -> list[dict]:
        if not candidates: return []
        pairs = [[query, c["metadata"].get("content", "")[:2000]] for c in candidates]
        scores = self.model.compute_score(pairs, normalize=True)

        if not isinstance(scores, list):
            scores = [float(scores)] * len(candidates)

        for i, c in enumerate(candidates):
            c["rerank_score"] = round(float(scores[i]), 4)
            c["original_score"] = c.get("score", 0)

        candidates.sort(key=lambda x: x.get("rerank_score", 0), reverse=True)
        # 过滤低相关度
        filtered = [c for c in candidates if c.get("rerank_score", 0) >= 0.2]
        return filtered[:top_k]


reranker_service = RerankerService()
