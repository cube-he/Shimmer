"""食谱笔记接口"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.recipe import Recipe
from app.models.note import RecipeNote
from app.schemas.note import NoteCreate, NoteUpdate, NoteResponse, NoteListResponse

router = APIRouter()


@router.post("/{recipe_id}", response_model=NoteResponse, status_code=201, summary="创建笔记")
async def create_note(
    recipe_id: int,
    data: NoteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a note for a recipe"""
    # Check recipe exists
    recipe_result = await db.execute(select(Recipe).where(Recipe.id == recipe_id))
    if not recipe_result.scalar_one_or_none():
        raise HTTPException(404, "食谱不存在")

    note = RecipeNote(
        user_id=current_user.id,
        recipe_id=recipe_id,
        **data.model_dump()
    )
    db.add(note)
    await db.commit()
    await db.refresh(note)

    return NoteResponse(
        **{c.name: getattr(note, c.name) for c in note.__table__.columns},
        user_nickname=current_user.nickname,
        user_avatar=current_user.avatar_url,
    )


@router.get("/{recipe_id}", response_model=NoteListResponse, summary="获取食谱笔记列表")
async def list_notes(
    recipe_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List notes for a recipe"""
    base_query = select(RecipeNote).where(
        RecipeNote.recipe_id == recipe_id,
        RecipeNote.is_public == True,
    )

    count_result = await db.execute(select(func.count()).select_from(base_query.subquery()))
    total = count_result.scalar() or 0

    query = base_query.order_by(RecipeNote.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    notes = result.scalars().all()

    items = []
    for note in notes:
        user_result = await db.execute(select(User).where(User.id == note.user_id))
        user = user_result.scalar_one_or_none()
        items.append(NoteResponse(
            **{c.name: getattr(note, c.name) for c in note.__table__.columns},
            user_nickname=user.nickname if user else "匿名",
            user_avatar=user.avatar_url if user else "",
        ))

    return NoteListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/my/{recipe_id}", response_model=list[NoteResponse], summary="获取我的笔记")
async def my_notes(
    recipe_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get my notes for a recipe"""
    result = await db.execute(
        select(RecipeNote).where(
            RecipeNote.user_id == current_user.id,
            RecipeNote.recipe_id == recipe_id,
        ).order_by(RecipeNote.created_at.desc())
    )
    notes = result.scalars().all()
    return [
        NoteResponse(
            **{c.name: getattr(n, c.name) for c in n.__table__.columns},
            user_nickname=current_user.nickname,
            user_avatar=current_user.avatar_url,
        )
        for n in notes
    ]


@router.put("/{note_id}", response_model=NoteResponse, summary="更新笔记")
async def update_note(
    note_id: int,
    data: NoteUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(RecipeNote).where(RecipeNote.id == note_id))
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(404, "笔记不存在")
    if note.user_id != current_user.id:
        raise HTTPException(403, "无权修改此笔记")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(note, key, value)

    await db.commit()
    await db.refresh(note)
    return NoteResponse(
        **{c.name: getattr(note, c.name) for c in note.__table__.columns},
        user_nickname=current_user.nickname,
        user_avatar=current_user.avatar_url,
    )


@router.delete("/{note_id}", summary="删除笔记")
async def delete_note(
    note_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    result = await db.execute(select(RecipeNote).where(RecipeNote.id == note_id))
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(404, "笔记不存在")
    if note.user_id != current_user.id:
        raise HTTPException(403, "无权删除此笔记")

    await db.delete(note)
    await db.commit()
    return {"message": "笔记已删除"}
