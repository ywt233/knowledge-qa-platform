"""
中间件：请求日志、异常处理、认证
"""
import time
import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import JSONResponse
from loguru import logger
from app.core.config import settings


class RequestLogMiddleware(BaseHTTPMiddleware):
    """请求日志中间件"""

    async def dispatch(self, request: Request, call_next):
        request_id = str(uuid.uuid4())[:8]
        request.state.request_id = request_id

        start = time.time()
        # 获取客户端真实 IP
        forwarded = request.headers.get("X-Forwarded-For")
        request.state.client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")

        response = await call_next(request)
        elapsed = (time.time() - start) * 1000

        logger.info(
            f"[{request_id}] {request.method} {request.url.path} "
            f"→ {response.status_code} ({elapsed:.0f}ms)"
        )
        response.headers["X-Request-Id"] = request_id
        return response


class ExceptionHandlerMiddleware(BaseHTTPMiddleware):
    """全局异常处理中间件"""

    async def dispatch(self, request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as e:
            logger.exception(f"Unhandled exception: {e}")
            return JSONResponse(
                status_code=500,
                content={
                    "code": 500,
                    "message": "服务器内部错误，请稍后重试",
                    "detail": str(e) if settings.DEBUG else None,
                },
            )
