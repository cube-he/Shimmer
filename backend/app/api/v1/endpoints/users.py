"""用户相关接口"""
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
import json

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, UserPreferencesUpdate
from app.services.storage import upload_image

router = APIRouter()


@router.get("/me", response_model=UserResponse, summary="获取当前用户信息")
async def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse, summary="更新用户信息")
async def update_me(
    data: UserUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(current_user, key, value)
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.put("/me/preferences", response_model=UserResponse, summary="更新口味偏好")
async def update_preferences(
    data: UserPreferencesUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.taste_preferences is not None:
        current_user.taste_preferences = json.dumps(data.taste_preferences, ensure_ascii=False)
    if data.dietary_restrictions is not None:
        current_user.dietary_restrictions = json.dumps(data.dietary_restrictions, ensure_ascii=False)
    if data.allergens is not None:
        current_user.allergens = json.dumps(data.allergens, ensure_ascii=False)
    if data.cuisine_preferences is not None:
        current_user.cuisine_preferences = json.dumps(data.cuisine_preferences, ensure_ascii=False)

    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.post("/me/avatar", summary="上传头像")
async def upload_avatar(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """上传用户头像，自动缩放到 200x200"""
    url = await upload_image(file, folder="avatars")
    current_user.avatar_url = url
    await db.commit()
    return {"avatar_url": current_user.avatar_url}
