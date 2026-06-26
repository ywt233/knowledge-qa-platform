"""向量数据库抽象 + ChromaDB 实现"""
from abc import ABC, abstractmethod
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.core.config import settings


class VectorDBClient(ABC):
    @abstractmethod
    async def create_collection(self, name: str, dimension: int): pass
    @abstractmethod
    async def add_vectors(self, collection: str, ids: list[str], vectors: list[list[float]], metadatas: list[dict]): pass
    @abstractmethod
    async def search(self, collection: str, query_vector: list[float], top_k: int, filter_: dict = None) -> list[dict]: pass
    @abstractmethod
    async def delete_collection(self, name: str): pass


class ChromaClient(VectorDBClient):
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMADB_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    async def create_collection(self, name: str, dimension: int):
        try:
            self.client.create_collection(name=name, metadata={"hnsw:space": "cosine"})
        except Exception as e:
            if "already exists" not in str(e).lower():
                from loguru import logger
                logger.warning(f"ChromaDB create_collection failed: {e}")

    async def add_vectors(self, collection: str, ids: list[str], vectors: list[list[float]], metadatas: list[dict]):
        col = self.client.get_collection(collection)
        col.add(ids=ids, embeddings=vectors, metadatas=metadatas)

    async def search(self, collection: str, query_vector: list[float], top_k: int, filter_: dict = None) -> list[dict]:
        col = self.client.get_collection(collection)
        results = col.query(query_embeddings=[query_vector], n_results=top_k, where=filter_)
        return [
            {"id": results["ids"][0][i], "score": 1 - results["distances"][0][i],
             "metadata": results["metadatas"][0][i] if results["metadatas"] else {}}
            for i in range(len(results["ids"][0]))
        ]

    async def delete_collection(self, name: str):
        try: self.client.delete_collection(name)
        except Exception: pass


vector_db = ChromaClient()
