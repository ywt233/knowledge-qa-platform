"""
应用配置管理
"""
from pydantic import Field
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """应用配置"""

    # 应用基本信息
    APP_NAME: str = "知识库问答平台"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000"]

    # MySQL 数据库
    DB_HOST: str = "127.0.0.1"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "123456"
    DB_NAME: str = "knowledge_qa"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10

    @property
    def DATABASE_URL(self) -> str:
        return f"mysql+aiomysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Redis
    REDIS_HOST: str = "127.0.0.1"
    REDIS_PORT: int = 6379
    REDIS_PASSWORD: str = ""
    REDIS_DB: int = 0

    @property
    def REDIS_URL(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # Celery
    CELERY_BROKER_URL: str = ""
    CELERY_RESULT_BACKEND: str = ""

    # JWT
    JWT_SECRET_KEY: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    # LLM 配置
    LLM_DEFAULT_MODEL: str = "deepseek-v4-flash"          # DeepSeek-V3
    LLM_DEFAULT_API_KEY: str = Field(default="", validation_alias="DEEP_SEEK_API_KEY")
    LLM_DEFAULT_BASE_URL: str = "https://api.deepseek.com"

    LLM_LOCAL_MODEL: str = "qwen3-235b"               # 千问私有部署
    LLM_LOCAL_BASE_URL: str = "http://localhost:8001/v1"

    # HuggingFace 缓存目录
    HF_HOME: str = "e:/hf_model"

    # Embedding 模型 — local | ollama
    EMBEDDING_PROVIDER: str = "local"
    EMBEDDING_MODEL: str = "BAAI/bge-m3"
    EMBEDDING_DEVICE: str = "cpu"
    OLLAMA_EMBEDDING_MODEL: str = "qwen3-embedding:0.6b"
    OLLAMA_BASE_URL: str = "http://localhost:11434"

    # Reranker 模型
    RERANKER_MODEL: str = "e:/hf_model/BAAI/bge-reranker-v2-m3"
    RERANKER_DEVICE: str = "cpu"

    # 向量数据库
    VECTOR_DB_TYPE: str = "chromadb"                  # chromadb | milvus
    CHROMADB_PERSIST_DIR: str = "./data/chromadb"
    MILVUS_HOST: str = "127.0.0.1"
    MILVUS_PORT: int = 19530

    # 对象存储 (MinIO)
    MINIO_ENDPOINT: str = "127.0.0.1:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin"
    MINIO_BUCKET: str = "knowledge-docs"
    MINIO_SECURE: bool = False

    # 文件上传
    MAX_UPLOAD_SIZE_MB: int = 100
    ALLOWED_EXTENSIONS: List[str] = [
        ".pdf", ".doc", ".docx", ".xls", ".xlsx",
        ".ppt", ".pptx", ".md", ".txt", ".html",
        ".png", ".jpg", ".jpeg", ".csv",
    ]

    # 文档切片
    CHUNK_SIZE: int = 500
    CHUNK_OVERLAP: int = 50

    # 检索
    RETRIEVAL_TOP_K: int = 10
    RERANK_TOP_K: int = 5
    HYBRID_SEARCH_WEIGHT: float = 0.7   # 向量检索权重 (0~1)

    # 日志
    LOG_LEVEL: str = "INFO"
    LOG_DIR: str = "./logs"

    model_config = {"env_file": ".env", "case_sensitive": True}


settings = Settings()

# 将 HF_HOME 注入系统环境变量，sentence-transformers / FlagEmbedding 会读取
import os
os.environ["HF_HOME"] = settings.HF_HOME
