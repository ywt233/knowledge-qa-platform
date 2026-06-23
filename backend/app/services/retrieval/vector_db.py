"""
向量数据库客户端
"""
from abc import ABC, abstractmethod
from app.core.config import settings


class VectorDBClient(ABC):
    """向量数据库抽象基类"""

    @abstractmethod
    async def create_collection(self, name: str, dimension: int):
        pass

    @abstractmethod
    async def add_vectors(self, collection: str, ids: list[str], vectors: list[list[float]], metadatas: list[dict]):
        pass

    @abstractmethod
    async def search(self, collection: str, query_vector: list[float], top_k: int, filter_: dict = None) -> list[dict]:
        pass

    @abstractmethod
    async def delete_collection(self, name: str):
        pass


def create_vector_db_client() -> VectorDBClient:
    """工厂方法：根据配置创建向量库客户端"""
    if settings.VECTOR_DB_TYPE == "chromadb":
        from app.services.retrieval.chroma_client import ChromaClient
        return ChromaClient()
    elif settings.VECTOR_DB_TYPE == "milvus":
        from app.services.retrieval.milvus_client import MilvusClient
        return MilvusClient()
    else:
        raise ValueError(f"Unsupported vector DB type: {settings.VECTOR_DB_TYPE}")


vector_db = create_vector_db_client()
