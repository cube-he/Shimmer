"""数据导出接口"""
import json
import csv
import io
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe, RecipeIngredient, CookingStep
from app.models.meal_plan import MealPlan, MealPlanItem
from app.models.shopping_list import ShoppingList, ShoppingListItem

router = APIRouter()


@router.get("/recipes", summary="导出我的食谱")
async def export_recipes(
    format: str = Query("json", regex="^(json|csv)$"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export user's recipes as JSON or CSV"""
    result = await db.execute(
        select(Recipe).where(Recipe.author_id == current_user.id).order_by(Recipe.created_at.desc())
    )
    recipes = result.scalars().all()

    if not recipes:
        raise HTTPException(404, "没有找到食谱")

    if format == "json":
        data = []
        for r in recipes:
            # Load ingredients
            ing_result = await db.execute(
                select(RecipeIngredient).where(RecipeIngredient.recipe_id == r.id)
            )
            ingredients = ing_result.scalars().all()

            # Load steps
            step_result = await db.execute(
                select(CookingStep).where(CookingStep.recipe_id == r.id).order_by(CookingStep.step_number)
            )
            steps = step_result.scalars().all()

            data.append({
                "title": r.title,
                "description": r.description,
                "category": r.category,
                "cuisine_type": r.cuisine_type,
                "prep_time": r.prep_time,
                "cook_time": r.cook_time,
                "total_time": r.total_time,
                "servings": r.servings,
                "difficulty": r.difficulty.value if r.difficulty else "medium",
                "calories": r.calories,
                "protein": r.protein,
                "carbs": r.carbs,
                "fat": r.fat,
                "ingredients": [
                    {"name": i.name, "amount": i.amount, "unit": i.unit, "category": i.category}
                    for i in ingredients
                ],
                "steps": [
                    {"step": s.step_number, "instruction": s.instruction, "duration": s.duration, "tip": s.tip}
                    for s in steps
                ],
                "created_at": r.created_at.isoformat() if r.created_at else None,
            })

        content = json.dumps({"recipes": data, "exported_at": datetime.utcnow().isoformat(), "count": len(data)}, ensure_ascii=False, indent=2)
        return StreamingResponse(
            io.BytesIO(content.encode("utf-8")),
            media_type="application/json",
            headers={"Content-Disposition": f"attachment; filename=shimmer_recipes_{datetime.now().strftime('%Y%m%d')}.json"},
        )

    else:  # CSV
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(["标题", "分类", "菜系", "准备时间", "烹饪时间", "总时间", "份量", "难度", "热量", "蛋白质", "碳水", "脂肪", "创建日期"])
        for r in recipes:
            writer.writerow([
                r.title, r.category, r.cuisine_type,
                r.prep_time, r.cook_time, r.total_time, r.servings,
                r.difficulty.value if r.difficulty else "medium",
                r.calories, r.protein, r.carbs, r.fat,
                r.created_at.strftime("%Y-%m-%d") if r.created_at else "",
            ])

        return StreamingResponse(
            io.BytesIO(output.getvalue().encode("utf-8-sig")),  # BOM for Excel
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename=shimmer_recipes_{datetime.now().strftime('%Y%m%d')}.csv"},
        )


@router.get("/meal-plan", summary="导出膳食计划")
async def export_meal_plan(
    plan_id: int = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export meal plan as JSON"""
    if plan_id:
        result = await db.execute(select(MealPlan).where(MealPlan.id == plan_id, MealPlan.user_id == current_user.id))
    else:
        result = await db.execute(
            select(MealPlan).where(MealPlan.user_id == current_user.id).order_by(MealPlan.created_at.desc()).limit(1)
        )
    plan = result.scalar_one_or_none()
    if not plan:
        raise HTTPException(404, "没有找到膳食计划")

    items_result = await db.execute(
        select(MealPlanItem).where(MealPlanItem.meal_plan_id == plan.id).order_by(MealPlanItem.plan_date)
    )
    items = items_result.scalars().all()

    # Load recipe titles
    plan_items = []
    for item in items:
        recipe_result = await db.execute(select(Recipe).where(Recipe.id == item.recipe_id))
        recipe = recipe_result.scalar_one_or_none()
        plan_items.append({
            "date": item.plan_date.isoformat(),
            "meal_type": item.meal_type.value if item.meal_type else "lunch",
            "recipe_title": recipe.title if recipe else "未知",
            "recipe_id": item.recipe_id,
            "is_completed": item.is_completed,
            "note": item.note or "",
        })

    data = {
        "plan_name": plan.name,
        "week_start": plan.week_start.isoformat(),
        "week_end": plan.week_end.isoformat(),
        "servings": plan.servings,
        "items": plan_items,
        "exported_at": datetime.utcnow().isoformat(),
    }

    content = json.dumps(data, ensure_ascii=False, indent=2)
    return StreamingResponse(
        io.BytesIO(content.encode("utf-8")),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=shimmer_meal_plan_{datetime.now().strftime('%Y%m%d')}.json"},
    )


@router.get("/shopping-list", summary="导出购物清单")
async def export_shopping_list(
    list_id: int = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export shopping list as JSON or printable text"""
    if list_id:
        result = await db.execute(select(ShoppingList).where(ShoppingList.id == list_id, ShoppingList.user_id == current_user.id))
    else:
        result = await db.execute(
            select(ShoppingList).where(ShoppingList.user_id == current_user.id, ShoppingList.is_active == True).limit(1)
        )
    sl = result.scalar_one_or_none()
    if not sl:
        raise HTTPException(404, "没有找到购物清单")

    items_result = await db.execute(
        select(ShoppingListItem).where(ShoppingListItem.shopping_list_id == sl.id).order_by(ShoppingListItem.category, ShoppingListItem.sort_order)
    )
    items = items_result.scalars().all()

    # Group by category
    groups = {}
    for item in items:
        cat = item.category or "其他"
        if cat not in groups:
            groups[cat] = []
        groups[cat].append({
            "name": item.name,
            "amount": item.amount,
            "unit": item.unit,
            "is_purchased": item.is_purchased,
            "note": item.note or "",
        })

    data = {
        "list_name": sl.name,
        "total_items": len(items),
        "purchased": sum(1 for i in items if i.is_purchased),
        "categories": groups,
        "exported_at": datetime.utcnow().isoformat(),
    }

    content = json.dumps(data, ensure_ascii=False, indent=2)
    return StreamingResponse(
        io.BytesIO(content.encode("utf-8")),
        media_type="application/json",
        headers={"Content-Disposition": f"attachment; filename=shimmer_shopping_list_{datetime.now().strftime('%Y%m%d')}.json"},
    )
