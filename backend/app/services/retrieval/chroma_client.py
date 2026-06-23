"""
ChromaDB 客户端实现
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from app.services.retrieval.vector_db import VectorDBClient
from app.core.config import settings


class ChromaClient(VectorDBClient):
    """ChromaDB 实现"""

    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=settings.CHROMADB_PERSIST_DIR,
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    async def create_collection(self, name: str, dimension: int):
        return self.client.create_collection(name=name)

    async def add_vectors(self, collection: str, ids: list[str], vectors: list[list[float]], metadatas: list[dict]):
        col = self.client.get_collection(collection)
        col.add(ids=ids, embeddings=vectors, metadatas=metadatas)

    async def search(self, collection: str, query_vector: list[float], top_k: int, filter_: dict = None) -> list[dict]:
        col = self.client.get_collection(collection)
        results = col.query(query_embeddings=[query_vector], n_results=top_k, where=filter_)
        # 格式化为统一返回结构
        return [
            {
                "id": results["ids"][0][i],
                "score": 1 - results["distances"][0][i],  # 距离转相似度
                "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
            }
            for i in range(len(results["ids"][0]))
        ]

    async def delete_collection(self, name: str):
        self.client.delete_collection(name)
