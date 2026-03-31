"""收藏相关 Schema"""
from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class FavoriteResponse(BaseModel):
    id: int
    user_id: int
    recipe_id: int
    created_at: datetime
    # Inline recipe info
    recipe_title: Optional[str] = None
    recipe_cover: Optional[str] = None
    recipe_total_time: Optional[int] = None

    class Config:
        from_attributes = True


class FavoriteListResponse(BaseModel):
    items: list[FavoriteResponse]
    total: int
    page: int
    page_size: int


class FavoriteToggleResponse(BaseModel):
    is_favorited: bool
    favorite_count: int
