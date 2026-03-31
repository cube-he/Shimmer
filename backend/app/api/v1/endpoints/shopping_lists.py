"""购物清单相关接口"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe, RecipeIngredient
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.shopping_list import ShoppingList, ShoppingListItem
from app.schemas.shopping_list import (
    ShoppingListCreate, ShoppingListResponse, ShoppingListItemCreate,
    ShoppingListItemUpdate, ShoppingListItemResponse, GenerateFromPlanRequest,
)

router = APIRouter()


@router.get("/active", response_model=ShoppingListResponse, summary="获取当前购物清单")
async def get_active_list(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ShoppingList)
        .where(ShoppingList.user_id == current_user.id, ShoppingList.is_active == True)
        .order_by(ShoppingList.created_at.desc())
    )
    shopping_list = result.scalar_one_or_none()

    if shopping_list is None:
        shopping_list = ShoppingList(user_id=current_user.id)
        db.add(shopping_list)
        await db.commit()
        await db.refresh(shopping_list)

    return _build_list_response(shopping_list)


@router.post("", response_model=ShoppingListResponse, status_code=201, summary="创建购物清单")
async def create_list(
    data: ShoppingListCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 将之前的清单设为非活跃
    result = await db.execute(
        select(ShoppingList)
        .where(ShoppingList.user_id == current_user.id, ShoppingList.is_active == True)
    )
    for old_list in result.scalars().all():
        old_list.is_active = False

    shopping_list = ShoppingList(user_id=current_user.id, **data.model_dump())
    db.add(shopping_list)
    await db.commit()
    await db.refresh(shopping_list)
    return _build_list_response(shopping_list)


@router.post("/{list_id}/items", response_model=ShoppingListItemResponse, status_code=201, summary="添加清单项")
async def add_item(
    list_id: int,
    data: ShoppingListItemCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ShoppingList)
        .where(ShoppingList.id == list_id, ShoppingList.user_id == current_user.id)
    )
    shopping_list = result.scalar_one_or_none()
    if shopping_list is None:
        raise HTTPException(status_code=404, detail="购物清单不存在")

    item = ShoppingListItem(shopping_list_id=list_id, **data.model_dump())
    db.add(item)
    await db.commit()
    await db.refresh(item)
    return item


@router.put("/items/{item_id}", response_model=ShoppingListItemResponse, summary="更新清单项")
async def update_item(
    item_id: int,
    data: ShoppingListItemUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShoppingListItem).where(ShoppingListItem.id == item_id))
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="清单项不存在")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)
    await db.commit()
    await db.refresh(item)
    return item


@router.delete("/items/{item_id}", summary="删除清单项")
async def delete_item(
    item_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(ShoppingListItem).where(ShoppingListItem.id == item_id))
    item = result.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="清单项不存在")

    await db.delete(item)
    await db.commit()
    return {"message": "已从清单中移除"}


@router.post("/generate-from-plan", response_model=ShoppingListResponse, summary="从膳食计划生成购物清单")
async def generate_from_plan(
    data: GenerateFromPlanRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """根据膳食计划自动生成购物清单，合并相同食材"""
    # 获取膳食计划
    plan_result = await db.execute(
        select(MealPlan)
        .where(MealPlan.id == data.meal_plan_id, MealPlan.user_id == current_user.id)
    )
    plan = plan_result.scalar_one_or_none()
    if plan is None:
        raise HTTPException(status_code=404, detail="膳食计划不存在")

    # 获取或创建购物清单
    if data.merge_existing:
        list_result = await db.execute(
            select(ShoppingList)
            .where(ShoppingList.user_id == current_user.id, ShoppingList.is_active == True)
        )
        shopping_list = list_result.scalar_one_or_none()
    else:
        shopping_list = None

    if shopping_list is None:
        shopping_list = ShoppingList(
            user_id=current_user.id,
            name=f"膳食计划购物清单",
            meal_plan_id=data.meal_plan_id,
        )
        db.add(shopping_list)
        await db.flush()

    # 收集所有食材
    ingredient_map = {}
    for plan_item in plan.items:
        recipe_result = await db.execute(select(Recipe).where(Recipe.id == plan_item.recipe_id))
        recipe = recipe_result.scalar_one_or_none()
        if recipe is None:
            continue

        for ing in recipe.ingredients:
            key = ing.name.strip()
            if key in ingredient_map:
                ingredient_map[key]["recipes"].append(recipe.id)
            else:
                ingredient_map[key] = {
                    "name": ing.name,
                    "amount": ing.amount,
                    "unit": ing.unit,
                    "category": _guess_category(ing.name),
                    "recipes": [recipe.id],
                }

    # 添加到购物清单
    sort_order = 0
    for key, ing_data in ingredient_map.items():
        item = ShoppingListItem(
            shopping_list_id=shopping_list.id,
            name=ing_data["name"],
            amount=ing_data["amount"],
            unit=ing_data["unit"],
            category=ing_data["category"],
            source_recipe_id=ing_data["recipes"][0],
            sort_order=sort_order,
        )
        db.add(item)
        sort_order += 1

    await db.commit()
    await db.refresh(shopping_list)
    return _build_list_response(shopping_list)


def _build_list_response(shopping_list: ShoppingList) -> ShoppingListResponse:
    items = shopping_list.items or []
    return ShoppingListResponse(
        id=shopping_list.id,
        user_id=shopping_list.user_id,
        name=shopping_list.name,
        is_active=shopping_list.is_active,
        meal_plan_id=shopping_list.meal_plan_id,
        items=[ShoppingListItemResponse.model_validate(item) for item in items],
        total_items=len(items),
        purchased_items=sum(1 for item in items if item.is_purchased),
        created_at=shopping_list.created_at,
    )


def _guess_category(name: str) -> str:
    """根据食材名称猜测分类"""
    vegetables = ["菜", "瓜", "豆", "菇", "笋", "藕", "萝卜", "番茄", "洋葱", "土豆", "茄"]
    meats = ["肉", "鸡", "鸭", "鱼", "虾", "蟹", "牛", "羊", "猪", "排骨"]
    seasonings = ["酱", "油", "醋", "盐", "糖", "料酒", "胡椒", "辣", "蒜", "姜", "葱"]
    fruits = ["果", "莓", "橙", "苹", "香蕉", "柠檬"]

    for keyword in vegetables:
        if keyword in name:
            return "蔬菜类"
    for keyword in meats:
        if keyword in name:
            return "肉类"
    for keyword in seasonings:
        if keyword in name:
            return "调料类"
    for keyword in fruits:
        if keyword in name:
            return "水果类"
    return "其他"
