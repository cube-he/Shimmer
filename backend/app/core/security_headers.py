"""
安全响应头中间件
"""
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """添加安全响应头的中间件"""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        # 防止 MIME 类型嗅探
        response.headers["X-Content-Type-Options"] = "nosniff"
        # 防止点击劫持
        response.headers["X-Frame-Options"] = "DENY"
        # XSS 保护
        response.headers["X-XSS-Protection"] = "1; mode=block"
        # Referrer 策略
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        # 权限策略
        response.headers["Permissions-Policy"] = (
            "camera=(), microphone=(), geolocation=()"
        )
        # 移除 Server 头，隐藏服务器信息
        if "server" in response.headers:
            del response.headers["server"]
        return response
