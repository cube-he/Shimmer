"""AI 功能接口"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.rate_limit import ai_rate_limit
from app.models.user import User
from app.models.recipe import Recipe
from app.schemas.ai import (
    AIRecommendationRequest, AIRecommendationResponse,
    AIParseRecipeRequest, AIParseRecipeResponse,
    AINutritionAnalysisRequest, AINutritionAnalysisResponse,
)
from app.services.ai_service import AIService

router = APIRouter()


@router.post("/recommend", response_model=AIRecommendationResponse, summary="AI 智能推荐食谱", dependencies=[Depends(ai_rate_limit)])
async def ai_recommend(
    request: AIRecommendationRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    根据用户口味偏好、冰箱食材、餐次等信息，AI智能推荐食谱。
    """
    ai_service = AIService()
    try:
        result = await ai_service.recommend_recipes(
            user=current_user,
            meal_type=request.meal_type,
            servings=request.servings,
            available_ingredients=request.available_ingredients,
            exclude_ingredients=request.exclude_ingredients,
            max_cook_time=request.max_cook_time,
            count=request.count,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI 推荐服务暂时不可用: {str(e)}")


@router.post("/parse-recipe", response_model=AIParseRecipeResponse, summary="AI 解析食谱", dependencies=[Depends(ai_rate_limit)])
async def ai_parse_recipe(
    request: AIParseRecipeRequest,
    current_user: User = Depends(get_current_user),
):
    """
    通过链接、文本或图片智能解析食谱内容。
    """
    if not request.url and not request.text and not request.image_base64:
        raise HTTPException(status_code=400, detail="请提供食谱链接、文本或图片")

    ai_service = AIService()
    try:
        result = await ai_service.parse_recipe(
            url=request.url,
            text=request.text,
            image_base64=request.image_base64,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解析失败: {str(e)}")


@router.post("/nutrition-analysis", response_model=AINutritionAnalysisResponse, summary="AI 营养分析", dependencies=[Depends(ai_rate_limit)])
async def ai_nutrition_analysis(
    request: AINutritionAnalysisRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    对食谱或食材列表进行营养成分分析。
    """
    ingredients = request.ingredients
    if request.recipe_id:
        result = await db.execute(select(Recipe).where(Recipe.id == request.recipe_id))
        recipe = result.scalar_one_or_none()
        if recipe is None:
            raise HTTPException(status_code=404, detail="食谱不存在")
        ingredients = [
            {"name": ing.name, "amount": ing.amount, "unit": ing.unit}
            for ing in recipe.ingredients
        ]

    if not ingredients:
        raise HTTPException(status_code=400, detail="请提供食材列表或食谱ID")

    ai_service = AIService()
    try:
        result = await ai_service.analyze_nutrition(ingredients)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")
