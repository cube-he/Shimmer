"""认证相关 Schema"""
from pydantic import BaseModel, Field


class SMSCodeRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="手机号")


class SMSCodeResponse(BaseModel):
    message: str = "验证码已发送"
    expires_in: int = 300


class LoginRequest(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="手机号")
    code: str = Field(..., min_length=4, max_length=6, description="验证码")


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class SocialLoginRequest(BaseModel):
    provider: str = Field(..., description="登录方式: wechat/weibo/email")
    code: str = Field(..., description="授权码")


class WeChatLoginRequest(BaseModel):
    code: str = Field(..., description="微信授权码")
