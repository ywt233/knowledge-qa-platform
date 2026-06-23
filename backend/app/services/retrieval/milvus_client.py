"""
Milvus 客户端实现 (生产环境)
"""
from app.services.retrieval.vector_db import VectorDBClient


class MilvusClient(VectorDBClient):
    """Milvus 实现"""

    def __init__(self):
        # TODO: 实现 Milvus 连接
        pass

    async def create_collection(self, name: str, dimension: int):
        pass

    async def add_vectors(self, collection: str, ids: list[str], vectors: list[list[float]], metadatas: list[dict]):
        pass

    async def search(self, collection: str, query_vector: list[float], top_k: int, filter_: dict = None) -> list[dict]:
        pass

    async def delete_collection(self, name: str):
        pass
