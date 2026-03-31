"""用户相关 Schema"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    nickname: str = Field(default="食光用户", max_length=50)
    avatar_url: str = ""
    bio: str = ""


class UserCreate(BaseModel):
    phone: str = Field(..., pattern=r"^1[3-9]\d{9}$", description="手机号")


class UserUpdate(BaseModel):
    nickname: Optional[str] = Field(None, max_length=50)
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    gender: Optional[str] = None
    cooking_skill_level: Optional[str] = None
    default_servings: Optional[int] = Field(None, ge=1, le=20)


class UserPreferencesUpdate(BaseModel):
    taste_preferences: Optional[List[str]] = None
    dietary_restrictions: Optional[List[str]] = None
    allergens: Optional[List[str]] = None
    cuisine_preferences: Optional[List[str]] = None


class UserResponse(UserBase):
    id: int
    phone: str
    gender: Optional[str] = None
    taste_preferences: str = "[]"
    dietary_restrictions: str = "[]"
    allergens: str = "[]"
    cuisine_preferences: str = "[]"
    cooking_skill_level: str = "beginner"
    default_servings: int = 2
    is_vip: bool = False
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class UserProfileResponse(BaseModel):
    id: int
    nickname: str
    avatar_url: str
    bio: str
    recipe_count: int = 0
    plan_count: int = 0

    class Config:
        from_attributes = True
