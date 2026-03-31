"""认证相关接口"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime, timezone

from app.core.database import get_db
from app.core.security import create_access_token, create_refresh_token, decode_token
from app.core.config import settings
from app.core.rate_limit import auth_rate_limit
from app.models.user import User
from app.schemas.auth import (
    SMSCodeRequest, SMSCodeResponse, LoginRequest, TokenResponse, RefreshTokenRequest,
)
from app.utils.sms import send_sms_code, verify_sms_code

router = APIRouter()


@router.post("/send-code", response_model=SMSCodeResponse, summary="发送验证码", dependencies=[Depends(auth_rate_limit)])
async def send_verification_code(request: SMSCodeRequest):
    """发送短信验证码到指定手机号"""
    try:
        await send_sms_code(request.phone)
        return SMSCodeResponse(message="验证码已发送", expires_in=300)
    except ValueError as e:
        raise HTTPException(status_code=429, detail=str(e))


@router.post("/login", response_model=TokenResponse, summary="手机号登录/注册", dependencies=[Depends(auth_rate_limit)])
async def login(request: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    手机号 + 验证码登录，如果用户不存在则自动注册。
    """
    # 验证验证码
    is_valid = await verify_sms_code(request.phone, request.code)
    if not is_valid:
        raise HTTPException(status_code=400, detail="验证码错误或已过期")

    # 查找或创建用户
    result = await db.execute(select(User).where(User.phone == request.phone))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(phone=request.phone, nickname=f"食光用户{request.phone[-4:]}")
        db.add(user)
        await db.flush()

    user.last_login_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(user)

    # 生成 Token
    token_data = {"sub": str(user.id), "phone": user.phone}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse, summary="刷新令牌")
async def refresh_token(request: RefreshTokenRequest, db: AsyncSession = Depends(get_db)):
    """使用 refresh_token 获取新的 access_token"""
    payload = decode_token(request.refresh_token)
    if payload.get("type") != "refresh":
        raise HTTPException(status_code=400, detail="无效的刷新令牌")

    user_id = payload.get("sub")
    result = await db.execute(select(User).where(User.id == int(user_id)))
    user = result.scalar_one_or_none()
    if user is None or not user.is_active:
        raise HTTPException(status_code=401, detail="用户不存在或已禁用")

    token_data = {"sub": str(user.id), "phone": user.phone}
    access_token = create_access_token(token_data)
    refresh_token = create_refresh_token(token_data)

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )
