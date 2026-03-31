"""膳食计划相关 Schema"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime


class MealPlanItemCreate(BaseModel):
    recipe_id: int
    plan_date: date
    meal_type: str = Field(..., description="breakfast/lunch/dinner/snack")
    note: str = ""


class MealPlanItemUpdate(BaseModel):
    recipe_id: Optional[int] = None
    plan_date: Optional[date] = None
    meal_type: Optional[str] = None
    note: Optional[str] = None
    is_completed: Optional[bool] = None


class MealPlanItemResponse(BaseModel):
    id: int
    recipe_id: int
    plan_date: date
    meal_type: str
    sort_order: int = 0
    note: str = ""
    is_completed: bool = False
    recipe_title: str = ""
    recipe_cover: str = ""
    recipe_time: int = 0

    class Config:
        from_attributes = True


class MealPlanCreate(BaseModel):
    week_start: date
    servings: int = Field(default=2, ge=1, le=20)
    name: str = ""


class MealPlanResponse(BaseModel):
    id: int
    user_id: int
    name: str
    week_start: date
    week_end: date
    servings: int
    items: List[MealPlanItemResponse] = []
    total_calories: float = 0
    total_recipes: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class WeeklyNutritionSummary(BaseModel):
    date: date
    meal_type: str
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0
