"""
索引构建异步任务
"""
from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="rebuild_index")
def rebuild_index(self, kb_id: int):
    """重建知识库向量索引"""
    pass
