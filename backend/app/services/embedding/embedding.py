"""
Embedding 向量化服务
"""
from sentence_transformers import SentenceTransformer
from app.core.config import settings


class EmbeddingService:
    """嵌入向量服务"""

    def __init__(self):
        self.model = None

    def load_model(self):
        """延迟加载模型"""
        if self.model is None:
            self.model = SentenceTransformer(
                settings.EMBEDDING_MODEL,
                device=settings.EMBEDDING_DEVICE,
            )

    async def embed(self, texts: list[str]) -> list[list[float]]:
        """批量文本向量化"""
        self.load_model()
        embeddings = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=False,
        )
        return embeddings.tolist()

    async def embed_query(self, query: str) -> list[float]:
        """单条查询向量化"""
        embeddings = await self.embed([query])
        return embeddings[0]

    @property
    def dimension(self) -> int:
        self.load_model()
        return self.model.get_sentence_embedding_dimension()


embedding_service = EmbeddingService()
