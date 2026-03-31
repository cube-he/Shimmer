"""笔记相关 Schema"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class NoteCreate(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    rating: Optional[float] = Field(None, ge=1, le=5)
    image_urls: str = "[]"
    actual_cook_time: Optional[int] = None
    actual_servings: Optional[int] = None
    difficulty_feedback: Optional[str] = Field(None, pattern="^(easier|same|harder)$")
    is_public: bool = True


class NoteUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=2000)
    rating: Optional[float] = Field(None, ge=1, le=5)
    image_urls: Optional[str] = None
    actual_cook_time: Optional[int] = None
    actual_servings: Optional[int] = None
    difficulty_feedback: Optional[str] = Field(None, pattern="^(easier|same|harder)$")
    is_public: Optional[bool] = None


class NoteResponse(BaseModel):
    id: int
    user_id: int
    recipe_id: int
    content: str
    rating: Optional[float] = None
    image_urls: str = "[]"
    actual_cook_time: Optional[int] = None
    actual_servings: Optional[int] = None
    difficulty_feedback: Optional[str] = None
    is_public: bool = True
    created_at: datetime
    updated_at: datetime
    # User info
    user_nickname: Optional[str] = None
    user_avatar: Optional[str] = None

    class Config:
        from_attributes = True


class NoteListResponse(BaseModel):
    items: list[NoteResponse]
    total: int
    page: int
    page_size: int
