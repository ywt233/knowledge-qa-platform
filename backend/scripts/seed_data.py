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
        await db.commit()
        print("种子数据创建成功\n  管理员: admin / Admin@123\n  测试:   test  / Test@123")


if __name__ == "__main__":
    asyncio.run(seed())
