"""
Celery 应用配置
"""
from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "knowledge_qa",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=[
        "app.tasks.document",
        "app.tasks.index",
        "app.tasks.cleanup",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Shanghai",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,   # 30 分钟超时
    task_soft_time_limit=25 * 60,
    worker_max_tasks_per_child=200,
)
