"""食谱相关 Schema"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class IngredientBase(BaseModel):
    name: str = Field(..., max_length=100)
    amount: str = ""
    unit: str = ""
    category: str = "main"  # main / seasoning
    is_optional: bool = False
    substitute: str = ""


class IngredientCreate(IngredientBase):
    pass


class IngredientResponse(IngredientBase):
    id: int
    sort_order: int = 0

    class Config:
        from_attributes = True


class CookingStepBase(BaseModel):
    step_number: int
    instruction: str
    image_url: str = ""
    duration: int = 0
    tip: str = ""


class CookingStepCreate(CookingStepBase):
    pass


class CookingStepResponse(CookingStepBase):
    id: int
    ai_enhanced: bool = False
    ai_tip: str = ""

    class Config:
        from_attributes = True


class RecipeBase(BaseModel):
    title: str = Field(..., max_length=200)
    description: str = ""
    cover_image_url: str = ""
    category: str = ""
    tags: str = "[]"
    cuisine_type: str = ""
    prep_time: int = 0
    cook_time: int = 0
    total_time: int = 0
    servings: int = 2
    difficulty: str = "medium"


class RecipeCreate(RecipeBase):
    ingredients: List[IngredientCreate] = []
    steps: List[CookingStepCreate] = []


class RecipeUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    cover_image_url: Optional[str] = None
    category: Optional[str] = None
    tags: Optional[str] = None
    cuisine_type: Optional[str] = None
    prep_time: Optional[int] = None
    cook_time: Optional[int] = None
    total_time: Optional[int] = None
    servings: Optional[int] = None
    difficulty: Optional[str] = None


class RecipeResponse(RecipeBase):
    id: int
    author_id: int
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0
    fiber: float = 0
    source: str = "manual"
    source_url: str = ""
    ai_recommendation_reason: str = ""
    is_public: bool = True
    is_featured: bool = False
    view_count: int = 0
    cook_count: int = 0
    favorite_count: int = 0
    ingredients: List[IngredientResponse] = []
    steps: List[CookingStepResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RecipeListResponse(BaseModel):
    id: int
    title: str
    cover_image_url: str = ""
    category: str = ""
    tags: str = "[]"
    total_time: int = 0
    difficulty: str = "medium"
    calories: float = 0
    cook_count: int = 0
    favorite_count: int = 0

    class Config:
        from_attributes = True


class RecipeImportRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None
    image_base64: Optional[str] = None


class RecipePaginationResponse(BaseModel):
    items: List[RecipeListResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
