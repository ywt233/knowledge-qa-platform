"""Embedding 服务 — 支持本地 bge-m3 / Ollama"""
import httpx
from app.core.config import settings


class EmbeddingService:
    def __init__(self):
        self._model = None

    @property
    def provider(self) -> str:
        return settings.EMBEDDING_PROVIDER  # "local" | "ollama"

    @property
    def dimension(self) -> int:
        if self.provider == "ollama":
            return 1024  # qwen3-embedding 0.6b 输出维度
        return self._local_model.get_sentence_embedding_dimension()

    @property
    def _local_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL, device=settings.EMBEDDING_DEVICE)
        return self._model

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if self.provider == "ollama":
            return await self._ollama_embed(texts)
        return self._local_model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()

    async def embed_query(self, query: str) -> list[float]:
        return (await self.embed([query]))[0]

    async def _ollama_embed(self, texts: list[str]) -> list[list[float]]:
        async with httpx.AsyncClient(timeout=120) as client:
            resp = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/embed",
                json={"model": settings.OLLAMA_EMBEDDING_MODEL, "input": texts},
            )
            resp.raise_for_status()
            return resp.json()["embeddings"]


embedding_service = EmbeddingService()
