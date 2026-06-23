"""
Reranker 重排序服务
"""
from FlagEmbedding import FlagReranker
from app.core.config import settings


class RerankerService:
    """重排序服务"""

    def __init__(self):
        self.model = None

    def load_model(self):
        if self.model is None:
            self.model = FlagReranker(
                settings.RERANKER_MODEL,
                use_fp16=(settings.RERANKER_DEVICE == "cuda"),
                device=settings.RERANKER_DEVICE,
            )

    async def rerank(self, query: str, candidates: list[dict], top_k: int) -> list[dict]:
        """对候选结果重排序"""
        self.load_model()

        pairs = [[query, c["metadata"].get("content", "")] for c in candidates]
        scores = self.model.compute_score(pairs, normalize=True)

        # 按分数重新排序
        for i, candidate in enumerate(candidates):
            if isinstance(scores, list):
                candidate["rerank_score"] = float(scores[i])
            else:
                candidate["rerank_score"] = float(scores)

        candidates.sort(key=lambda x: x.get("rerank_score", 0), reverse=True)
        return candidates[:top_k]


reranker_service = RerankerService()
