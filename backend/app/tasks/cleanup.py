"""
定时清理任务
"""
from app.tasks.celery_app import celery_app


@celery_app.task(bind=True, name="cleanup_expired_docs")
def cleanup_expired_docs(self):
    """清理过期文档"""
    pass


@celery_app.task(bind=True, name="cleanup_old_logs")
def cleanup_old_logs(self):
    """清理过期日志"""
    pass
