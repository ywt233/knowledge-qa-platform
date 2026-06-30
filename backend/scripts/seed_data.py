"""种子数据 — 默认管理员账号"""
import asyncio; import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.user import User


async def seed():
    async with AsyncSessionLocal() as db:
        r = await db.execute(select(User).where(User.username == "admin"))
        if r.scalar_one_or_none():
            print("管理员已存在，跳过"); return
        db.add(User(username="admin", email="admin@knowledge-qa.com", display_name="管理员",
                     hashed_password=hash_password("Admin@123"), role="admin"))
        db.add(User(username="test", email="test@knowledge-qa.com", display_name="测试用户",
                     hashed_password=hash_password("Test@123"), role="user"))
        # 写入系统默认配置
        from app.models.system import SystemConfig
        from sqlalchemy import func
        cnt = (await db.execute(select(func.count(SystemConfig.id)))).scalar() or 0
        if cnt == 0:
            defaults = [
                ("chunk_size", "500", "文档切片大小"),
                ("chunk_overlap", "50", "切片重叠字符数"),
                ("retrieval_top_k", "10", "检索候选数"),
                ("rerank_top_k", "5", "重排序返回数"),
                ("hybrid_search_weight", "0.7", "混合检索向量权重"),
                ("max_upload_size_mb", "100", "最大上传文件大小(MB)"),
                ("default_model", "deepseek-v4-flash", "默认LLM模型"),
            ]
            for key, value, desc in defaults:
                db.add(SystemConfig(key=key, value=value, description=desc))
        await db.commit()
        print("种子数据创建成功\n  管理员: admin / Admin@123\n  测试:   test  / Test@123")


if __name__ == "__main__":
    asyncio.run(seed())
