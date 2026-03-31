"""食谱相关接口"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import Optional

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe, RecipeIngredient, CookingStep
from app.schemas.recipe import (
    RecipeCreate, RecipeUpdate, RecipeResponse, RecipeListResponse, RecipePaginationResponse,
)

router = APIRouter()


@router.get("", response_model=RecipePaginationResponse, summary="获取食谱列表")
async def list_recipes(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    cuisine_type: Optional[str] = None,
    difficulty: Optional[str] = None,
    search: Optional[str] = None,
    sort_by: str = Query("created_at", regex="^(created_at|cook_count|favorite_count|total_time)$"),
    db: AsyncSession = Depends(get_db),
):
    """获取食谱列表，支持筛选和分页"""
    query = select(Recipe).where(Recipe.is_public == True)

    if category:
        query = query.where(Recipe.category == category)
    if cuisine_type:
        query = query.where(Recipe.cuisine_type == cuisine_type)
    if difficulty:
        query = query.where(Recipe.difficulty == difficulty)
    if search:
        query = query.where(
            or_(Recipe.title.contains(search), Recipe.description.contains(search))
        )

    # Total count
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0

    # Sorting
    sort_column = getattr(Recipe, sort_by, Recipe.created_at)
    query = query.order_by(sort_column.desc())

    # Pagination
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    recipes = result.scalars().all()

    return RecipePaginationResponse(
        items=[RecipeListResponse.model_validate(r) for r in recipes],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size,
    )


@router.get("/{recipe_id}", response_model=RecipeResponse, summary="获取食谱详情")
async def get_recipe(recipe_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")

    # 增加浏览计数
    recipe.view_count += 1
    await db.commit()
    return recipe


@router.post("", response_model=RecipeResponse, status_code=201, summary="创建食谱")
async def create_recipe(
    data: RecipeCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    recipe = Recipe(
        author_id=current_user.id,
        **data.model_dump(exclude={"ingredients", "steps"})
    )
    db.add(recipe)
    await db.flush()

    # 添加食材
    for i, ing_data in enumerate(data.ingredients):
        ingredient = RecipeIngredient(
            recipe_id=recipe.id, sort_order=i, **ing_data.model_dump()
        )
        db.add(ingredient)

    # 添加步骤
    for step_data in data.steps:
        step = CookingStep(recipe_id=recipe.id, **step_data.model_dump())
        db.add(step)

    await db.commit()
    await db.refresh(recipe)
    return recipe


@router.put("/{recipe_id}", response_model=RecipeResponse, summary="更新食谱")
async def update_recipe(
    recipe_id: int,
    data: RecipeUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")
    if recipe.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权修改此食谱")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(recipe, key, value)

    await db.commit()
    await db.refresh(recipe)
    return recipe


@router.delete("/{recipe_id}", summary="删除食谱")
async def delete_recipe(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")
    if recipe.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="无权删除此食谱")

    await db.delete(recipe)
    await db.commit()
    return {"message": "食谱已删除"}


@router.post("/{recipe_id}/cook", summary="标记做过")
async def mark_cooked(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")

    recipe.cook_count += 1
    await db.commit()
    return {"message": "已标记做过", "cook_count": recipe.cook_count}


@router.post("/{recipe_id}/favorite", summary="收藏/取消收藏")
async def toggle_favorite(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = result.scalar_one_or_none()
    if recipe is None:
        raise HTTPException(status_code=404, detail="食谱不存在")

    # Simplified toggle - in production, use a separate favorites table
    recipe.favorite_count += 1
    await db.commit()
    return {"message": "已收藏", "favorite_count": recipe.favorite_count}
