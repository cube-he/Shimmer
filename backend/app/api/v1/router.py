"""API v1 路由汇总"""
from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, recipes, meal_plans, shopping_lists, ai, favorites, notes, cooking, export

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(users.router, prefix="/users", tags=["用户"])
api_router.include_router(recipes.router, prefix="/recipes", tags=["食谱"])
api_router.include_router(favorites.router, prefix="/favorites", tags=["收藏"])
api_router.include_router(notes.router, prefix="/notes", tags=["笔记"])
api_router.include_router(meal_plans.router, prefix="/meal-plans", tags=["膳食计划"])
api_router.include_router(shopping_lists.router, prefix="/shopping-lists", tags=["购物清单"])
api_router.include_router(ai.router, prefix="/ai", tags=["AI 功能"])
api_router.include_router(cooking.router, prefix="/cooking", tags=["烹饪模式"])
api_router.include_router(export.router, prefix="/export", tags=["数据导出"])
