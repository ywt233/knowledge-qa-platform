"""审计日志服务"""
from app.core.database import AsyncSessionLocal
from app.models.system import AuditLog


class AuditService:

    async def log(self, user_id: int | None, username: str | None, action: str, resource: str = None,
                  detail: dict = None, ip_address: str = None):
        """异步写入审计日志（不阻塞主请求）"""
        async with AsyncSessionLocal() as db:
            try:
                db.add(AuditLog(user_id=user_id, username=username, action=action,
                                resource=resource, detail=detail, ip_address=ip_address))
                await db.commit()
            except Exception:
                pass


audit_service = AuditService()
