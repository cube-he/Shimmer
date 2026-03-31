"""收藏相关接口"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe
from app.models.favorite import UserFavorite
from app.schemas.favorite import FavoriteListResponse, FavoriteResponse, FavoriteToggleResponse

router = APIRouter()


@router.post("/{recipe_id}", response_model=FavoriteToggleResponse, summary="收藏/取消收藏")
async def toggle_favorite(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Toggle favorite status for a recipe"""
    # Check recipe exists
    recipe_result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    recipe = recipe_result.scalar_one_or_none()
    if not recipe:
        raise HTTPException(404, "食谱不存在")

    # Check if already favorited
    fav_result = await db.execute(
        select(UserFavorite).where(
            UserFavorite.user_id == current_user.id,
            UserFavorite.recipe_id == recipe_id,
        )
    )
    existing = fav_result.scalar_one_or_none()

    if existing:
        # Unfavorite
        await db.delete(existing)
        recipe.favorite_count = max(0, recipe.favorite_count - 1)
        is_favorited = False
    else:
        # Favorite
        fav = UserFavorite(user_id=current_user.id, recipe_id=recipe_id)
        db.add(fav)
        recipe.favorite_count += 1
        is_favorited = True

    await db.commit()
    return FavoriteToggleResponse(is_favorited=is_favorited, favorite_count=recipe.favorite_count)


@router.get("", response_model=FavoriteListResponse, summary="获取收藏列表")
async def list_favorites(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user's favorite recipes"""
    base_query = select(UserFavorite).where(UserFavorite.user_id == current_user.id)

    # Count
    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar() or 0

    # Fetch with recipe info
    query = (
        base_query
        .order_by(UserFavorite.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    result = await db.execute(query)
    favorites = result.scalars().all()

    items = []
    for fav in favorites:
        recipe_result = await db.execute(select(Recipe).where(Recipe.id == fav.recipe_id))
        recipe = recipe_result.scalar_one_or_none()
        items.append(FavoriteResponse(
            id=fav.id,
            user_id=fav.user_id,
            recipe_id=fav.recipe_id,
            created_at=fav.created_at,
            recipe_title=recipe.title if recipe else None,
            recipe_cover=recipe.cover_image_url if recipe else None,
            recipe_total_time=recipe.total_time if recipe else None,
        ))

    return FavoriteListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/check/{recipe_id}", summary="检查是否已收藏")
async def check_favorite(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(UserFavorite).where(
            UserFavorite.user_id == current_user.id,
            UserFavorite.recipe_id == recipe_id,
        )
    )
    existing = result.scalar_one_or_none()
    return {"is_favorited": existing is not None}
