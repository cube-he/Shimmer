"""AI 功能相关 Schema"""
from pydantic import BaseModel, Field
from typing import Optional, List


class AIRecommendationRequest(BaseModel):
    meal_type: str = Field(default="dinner", description="餐次: breakfast/lunch/dinner")
    servings: int = Field(default=2, ge=1, le=20)
    available_ingredients: List[str] = Field(default=[], description="冰箱里有的食材")
    exclude_ingredients: List[str] = Field(default=[], description="不想用的食材")
    max_cook_time: Optional[int] = Field(None, description="最长烹饪时间(分钟)")
    count: int = Field(default=3, ge=1, le=5, description="推荐数量")


class AIRecommendedRecipe(BaseModel):
    title: str
    description: str
    category: str
    tags: List[str] = []
    total_time: int = 0
    difficulty: str = "medium"
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0
    recommendation_reason: str = ""
    ingredients: List[dict] = []
    steps: List[dict] = []


class AIRecommendationResponse(BaseModel):
    recipes: List[AIRecommendedRecipe]
    nutrition_summary: dict = {}
    message: str = ""


class AIParseRecipeRequest(BaseModel):
    url: Optional[str] = None
    text: Optional[str] = None
    image_base64: Optional[str] = None


class AIParseRecipeResponse(BaseModel):
    success: bool
    recipe: Optional[dict] = None
    ai_notes: str = ""
    error: Optional[str] = None


class AINutritionAnalysisRequest(BaseModel):
    recipe_id: Optional[int] = None
    ingredients: Optional[List[dict]] = None


class AINutritionAnalysisResponse(BaseModel):
    calories: float = 0
    protein: float = 0
    carbs: float = 0
    fat: float = 0
    fiber: float = 0
    analysis: str = ""
    suggestions: List[str] = []
