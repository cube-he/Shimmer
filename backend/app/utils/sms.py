"""短信验证码服务"""
import random
import string
from app.core.config import settings
from app.core.redis import get_redis


async def generate_verification_code(length: int = 6) -> str:
    """生成数字验证码"""
    return ''.join(random.choices(string.digits, k=length))


async def send_sms_code(phone: str) -> str:
    """发送短信验证码并缓存到 Redis"""
    redis = await get_redis()

    # 检查发送频率（60秒内不能重复发送）
    rate_key = f"sms:rate:{phone}"
    if await redis.exists(rate_key):
        raise ValueError("验证码发送过于频繁，请60秒后再试")

    code = await generate_verification_code()

    # 缓存验证码（5分钟有效）
    code_key = f"sms:code:{phone}"
    await redis.setex(code_key, 300, code)
    await redis.setex(rate_key, 60, "1")

    # 开发环境不实际发送短信，打印到控制台
    if settings.APP_ENV == "development":
        print(f"[DEV SMS] 手机号: {phone}, 验证码: {code}")
        return code

    # 生产环境调用阿里云 SMS
    # TODO: 集成阿里云短信 SDK
    return code


async def verify_sms_code(phone: str, code: str) -> bool:
    """验证短信验证码"""
    redis = await get_redis()
    code_key = f"sms:code:{phone}"
    cached_code = await redis.get(code_key)

    if cached_code is None:
        return False
    if cached_code != code:
        return False

    # 验证成功后删除
    await redis.delete(code_key)
    return True
