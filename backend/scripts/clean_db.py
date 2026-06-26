"""清理测试数据"""
import asyncio, sys
sys.path.insert(0, '.')
from app.core.database import AsyncSessionLocal
from sqlalchemy import text

async def clean():
    async with AsyncSessionLocal() as db:
        for t in ['document_chunks', 'kb_documents', 'documents', 'messages', 'conversations', 'knowledge_bases']:
            await db.execute(text(f'DELETE FROM {t}'))
        await db.commit()
        print('清理完成')

asyncio.run(clean())
