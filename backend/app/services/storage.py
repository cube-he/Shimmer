"""
文件存储服务 - 支持本地存储和阿里云 OSS
"""
import os
import uuid
from abc import ABC, abstractmethod
from typing import Optional
from fastapi import UploadFile, HTTPException
from PIL import Image
import io
import logging

logger = logging.getLogger("shimmer")

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB
AVATAR_SIZE = (200, 200)


class StorageBackend(ABC):
    """存储后端抽象基类"""

    @abstractmethod
    async def upload(self, file_data: bytes, filename: str, folder: str) -> str:
        """上传文件，返回 URL"""
        pass

    @abstractmethod
    async def delete(self, url: str) -> bool:
        """删除文件，成功返回 True"""
        pass


class LocalStorage(StorageBackend):
    """本地文件系统存储"""

    def __init__(self, base_path: str = "./uploads", base_url: str = "/static/uploads"):
        self.base_path = base_path
        self.base_url = base_url

    async def upload(self, file_data: bytes, filename: str, folder: str) -> str:
        """保存到本地目录"""
        dir_path = os.path.join(self.base_path, folder)
        os.makedirs(dir_path, exist_ok=True)
        file_path = os.path.join(dir_path, filename)
        with open(file_path, "wb") as f:
            f.write(file_data)
        return f"{self.base_url}/{folder}/{filename}"

    async def delete(self, url: str) -> bool:
        """从本地删除文件"""
        if url.startswith(self.base_url):
            path = url.replace(self.base_url, self.base_path)
            if os.path.exists(path):
                os.remove(path)
                return True
        return False


class AliyunOSSStorage(StorageBackend):
    """阿里云 OSS 存储"""

    def __init__(
        self,
        access_key_id: str,
        access_key_secret: str,
        endpoint: str,
        bucket_name: str,
        cdn_domain: str = "",
    ):
        try:
            import oss2

            auth = oss2.Auth(access_key_id, access_key_secret)
            self.bucket = oss2.Bucket(auth, endpoint, bucket_name)
            self.cdn_domain = cdn_domain or f"https://{bucket_name}.{endpoint}"
        except ImportError:
            logger.warning("oss2 not installed, falling back to local storage")
            raise

    async def upload(self, file_data: bytes, filename: str, folder: str) -> str:
        """上传到 OSS"""
        key = f"{folder}/{filename}"
        self.bucket.put_object(key, file_data)
        return f"{self.cdn_domain}/{key}"

    async def delete(self, url: str) -> bool:
        """从 OSS 删除文件"""
        try:
            key = url.replace(self.cdn_domain + "/", "")
            self.bucket.delete_object(key)
            return True
        except Exception as e:
            logger.error(f"OSS delete error: {e}")
            return False


def get_storage() -> StorageBackend:
    """工厂函数 - 根据配置返回存储后端"""
    from app.core.config import settings

    if settings.OSS_ACCESS_KEY_ID and settings.OSS_ENDPOINT:
        try:
            return AliyunOSSStorage(
                access_key_id=settings.OSS_ACCESS_KEY_ID,
                access_key_secret=settings.OSS_ACCESS_KEY_SECRET,
                endpoint=settings.OSS_ENDPOINT,
                bucket_name=settings.OSS_BUCKET_NAME,
                cdn_domain=settings.OSS_CDN_DOMAIN,
            )
        except Exception as e:
            logger.warning(f"Failed to initialize OSS storage: {e}, falling back to local")
    return LocalStorage()


async def upload_image(file: UploadFile, folder: str = "images") -> str:
    """
    上传图片，包括验证和处理
    - 验证文件类型
    - 验证文件大小
    - 生成唯一文件名
    - 缩略图处理（头像）
    返回 URL
    """
    # 验证类型
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file.content_type}，仅支持 JPG/PNG/WebP",
        )

    # 读取和验证大小
    file_data = await file.read()
    if len(file_data) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件过大，最大 {MAX_FILE_SIZE // 1024 // 1024}MB",
        )

    # 生成文件名
    ext = file.filename.rsplit(".", 1)[-1] if file.filename else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"

    # 头像缩略图处理
    if folder == "avatars":
        try:
            img = Image.open(io.BytesIO(file_data))
            img = img.convert("RGB")
            img.thumbnail(AVATAR_SIZE, Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=85)
            file_data = buf.getvalue()
            filename = filename.rsplit(".", 1)[0] + ".jpg"
        except Exception as e:
            logger.error(f"Image processing error: {e}")
            raise HTTPException(
                status_code=400, detail="图片处理失败，请检查图片格式"
            )

    storage = get_storage()
    url = await storage.upload(file_data, filename, folder)
    logger.info(f"Uploaded {folder}/{filename} ({len(file_data)} bytes)")
    return url


async def delete_image(url: str):
    """根据 URL 删除图片"""
    storage = get_storage()
    await storage.delete(url)
