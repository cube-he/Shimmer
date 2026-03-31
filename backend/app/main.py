"""
食光 (Shimmer) - AI 智能烹饪助手 后端服务
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
import logging

from app.core.config import settings
from app.core.database import engine, Base
from app.core.middleware import RequestLoggingMiddleware, GlobalExceptionMiddleware, RateLimitHeaderMiddleware
from app.core.security_headers import SecurityHeadersMiddleware
from app.core.logging_config import setup_logging
from app.api.v1.router import api_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # Startup
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    setup_logging()
    logger = logging.getLogger("shimmer")
    logger.info("食光 (Shimmer) 后端服务启动中...")
    yield
    # Shutdown


app = FastAPI(
    title=settings.APP_NAME,
    description="食光 (Shimmer) - AI 智能烹饪助手 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Security Headers Middleware
app.add_middleware(SecurityHeadersMiddleware)

# CORS
cors_origins = settings.ALLOWED_ORIGINS.split(",") if settings.ALLOWED_ORIGINS else settings.CORS_ORIGINS
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global Exception & Logging Middleware (added in reverse order)
app.add_middleware(RateLimitHeaderMiddleware)
app.add_middleware(RequestLoggingMiddleware)
app.add_middleware(GlobalExceptionMiddleware)

# Static files for uploads
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
app.mount("/uploads", StaticFiles(directory=settings.UPLOAD_DIR), name="uploads")
os.makedirs("uploads", exist_ok=True)
app.mount("/static/uploads", StaticFiles(directory="uploads"), name="static_uploads")

# API Routes
app.include_router(api_router, prefix=settings.API_V1_PREFIX)


@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "shimmer-api", "version": "1.0.0"}
