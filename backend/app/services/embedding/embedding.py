"""Embedding 服务 — 支持本地 bge-m3 / Ollama"""
import json
import asyncio
from urllib.request import Request, urlopen
from app.core.config import settings


class EmbeddingService:
    def __init__(self):
        self._model = None

    @property
    def provider(self) -> str:
        return settings.EMBEDDING_PROVIDER

    @property
    def dimension(self) -> int:
        if self.provider == "ollama":
            return 1024
        return self._local_model.get_sentence_embedding_dimension()

    @property
    def _local_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(settings.EMBEDDING_MODEL, device=settings.EMBEDDING_DEVICE)
        return self._model

    async def embed(self, texts: list[str]) -> list[list[float]]:
        if self.provider == "ollama":
            return await asyncio.to_thread(self._ollama_embed, texts)
        return self._local_model.encode(texts, normalize_embeddings=True, show_progress_bar=False).tolist()

    async def embed_query(self, query: str) -> list[float]:
        return (await self.embed([query]))[0]

    def _ollama_embed(self, texts: list[str]) -> list[list[float]]:
        data = json.dumps({"model": settings.OLLAMA_EMBEDDING_MODEL, "input": texts}).encode()
        req = Request(f"{settings.OLLAMA_BASE_URL}/api/embed", data=data,
                      headers={"Content-Type": "application/json"})
        with urlopen(req, timeout=120) as resp:
            return json.loads(resp.read())["embeddings"]


embedding_service = EmbeddingService()
