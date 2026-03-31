"""购物清单相关 Schema"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ShoppingListItemCreate(BaseModel):
    name: str = Field(..., max_length=100)
    amount: str = ""
    unit: str = ""
    category: str = "其他"
    note: str = ""
    source_recipe_id: Optional[int] = None


class ShoppingListItemUpdate(BaseModel):
    name: Optional[str] = None
    amount: Optional[str] = None
    unit: Optional[str] = None
    category: Optional[str] = None
    is_purchased: Optional[bool] = None
    note: Optional[str] = None


class ShoppingListItemResponse(BaseModel):
    id: int
    name: str
    amount: str = ""
    unit: str = ""
    category: str = "其他"
    is_purchased: bool = False
    price: float = 0
    note: str = ""
    source_recipe_id: Optional[int] = None
    sort_order: int = 0

    class Config:
        from_attributes = True


class ShoppingListCreate(BaseModel):
    name: str = "本周购物清单"
    meal_plan_id: Optional[int] = None


class ShoppingListResponse(BaseModel):
    id: int
    user_id: int
    name: str
    is_active: bool = True
    meal_plan_id: Optional[int] = None
    items: List[ShoppingListItemResponse] = []
    total_items: int = 0
    purchased_items: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class GenerateFromPlanRequest(BaseModel):
    meal_plan_id: int
    merge_existing: bool = True
