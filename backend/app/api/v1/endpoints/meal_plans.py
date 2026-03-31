"""膳食计划相关接口"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import date, timedelta
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe
from app.models.meal_plan import MealPlan, MealPlanItem
from app.schemas.meal_plan import (
    MealPlanCreate, MealPlanResponse, MealPlanItemCreate,
    MealPlanItemUpdate, MealPlanItemResponse,
)

router = APIRouter()


@router.get("/current", response_model=MealPlanResponse, summary="获取本周膳食计划")
async def get_current_plan(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    result = await db.execute(
        select(MealPlan)
        .where(MealPlan.user_id == current_user.id)
        .where(MealPlan.week_start == week_start)
    )
    plan = result.scalar_one_or_none()

    if plan is None:
        # 自动创建本周计划
        plan = MealPlan(
            user_id=current_user.id,
            week_start=week_start,
            week_end=week_start + timedelta(days=6),
            servings=current_user.default_servings,
        )
        db.add(plan)
        await db.commit()
        await db.refresh(plan)

    return await _build_plan_response(plan, db)


@router.get("/{plan_id}", response_model=MealPlanResponse, summary="获取指定膳食计划")
async def get_plan(
    plan_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(MealPlan)
        .where(MealPlan.id == plan_id, MealPlan.user_id == current_user.id)
    )
    plan = result.scalar_one_or_none()
    if plan is None:
        raise HTTPException(status_code=404, detail="膳食计划不存在")
    return await _build_plan_response(plan, db)


@router.post("/{plan_id}/items", response_model=MealPlanItemResponse, status_code=201, summary="添加菜品到计划")
async def add_plan_item(
    plan_id: int,
    data: MealPlanItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 验证计划归属
    result = await db.execute(
        select(MealPlan).where(MealPlan.id == plan_id, MealPlan.user_id == current_user.id)
    )
    plan = result.scalar_one_or_none()
    if plan is None:
        raise HTTPException(status_code=404, detail="膳食计划不存在")

    # 验证食谱存在
    recipe_result = await db.execute(select(Recipe).where(Recipe.id == data.recipe_id))
    recipe = recipe_result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")

    item = MealPlanItem(meal_plan_id=plan_id, **data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)

    return MealPlanItemResponse(
        **{k: v for k, v in item.__dict__.items() if not k.startswith("_")},
        recipe_title=recipe.title,
        recipe_cover=recipe.cover_image_url,
        recipe_time=recipe.total_time,
    )


@router.put("/items/{item_id}", response_model=MealPlanItemResponse, summary="更新计划项")
async def update_plan_item(
    item_id: int,
    data: MealPlanItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(MealPlanItem).where(MealPlanItem.id == item_id))
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="计划项不存在")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)
    await db.commit()
    await db.refresh(item)

    recipe_result = await db.execute(select(Recipe).where(Recipe.id == item.recipe_id))
    recipe = recipe_result.scalar_one_or_none()

    return MealPlanItemResponse(
        **{k: v for k, v in item.__dict__.items() if not k.startswith("_")},
        recipe_title=recipe.title if recipe else "",
        recipe_cover=recipe.cover_image_url if recipe else "",
        recipe_time=recipe.total_time if recipe else 0,
    )


@router.delete("/items/{item_id}", summary="删除计划项")
async def delete_plan_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(MealPlanItem).where(MealPlanItem.id == item_id))
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="计划项不存在")

    await db.delete(item)
    await db.commit()
    return {"message": "已从计划中移除"}


async def _build_plan_response(plan: MealPlan, db: AsyncSession) -> MealPlanResponse:
    items_response = []
    total_calories = 0
    for item in plan.items:
        recipe_result = await db.execute(select(Recipe).where(Recipe.id == item.recipe_id))
        recipe = recipe_result.scalar_one_or_none()
        items_response.append(MealPlanItemResponse(
            id=item.id,
            recipe_id=item.recipe_id,
            plan_date=item.plan_date,
            meal_type=item.meal_type,
            sort_order=item.sort_order,
            note=item.note,
            is_completed=item.is_completed,
            recipe_title=recipe.title if recipe else "",
            recipe_cover=recipe.cover_image_url if recipe else "",
            recipe_time=recipe.total_time if recipe else 0,
        ))
        if recipe:
            total_calories += recipe.calories

    return MealPlanResponse(
        id=plan.id,
        user_id=plan.user_id,
        name=plan.name,
        week_start=plan.week_start,
        week_end=plan.week_end,
        servings=plan.servings,
        items=items_response,
        total_calories=total_calories,
        total_recipes=len(items_response),
        created_at=plan.created_at,
    )
