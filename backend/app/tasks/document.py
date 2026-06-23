"""
文档处理异步任务
"""
from app.tasks.celery_app import celery_app
from loguru import logger


@celery_app.task(bind=True, name="parse_document")
def parse_document(self, document_id: int):
    """解析文档：加载 → 解析 → 切片 → 向量化 → 存储"""
    logger.info(f"Starting document parsing: doc_id={document_id}")
    try:
        # TODO: 实现完整的文档处理流水线
        # 1. 从 MinIO 下载文件
        # 2. 调用 DocumentParser 解析
        # 3. 调用 ChunkSplitter 切片
        # 4. 调用 EmbeddingService 向量化
        # 5. 存入向量数据库
        # 6. 更新文档状态
        pass
    except Exception as e:
        logger.error(f"Document parsing failed: doc_id={document_id}, error={e}")
        # TODO: 更新文档状态为 FAILED
        raise
