from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.schemas.diary import DiaryEntryCreate, DiaryEntryResponse
from app.repositories.diary import DiaryRepository
from app.core.deps import get_current_user
from app.models.diary import DiaryEntry

router = APIRouter()


@router.get("", response_model=list[DiaryEntryResponse])
async def get_diary(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    result = await db.execute(
        select(DiaryEntry)
        .options(selectinload(DiaryEntry.game))
        .where(DiaryEntry.user_id == current_user.id)
        .order_by(DiaryEntry.played_on.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    return result.scalars().all()


@router.post("", response_model=DiaryEntryResponse, status_code=201)
async def log_entry(
    payload: DiaryEntryCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = DiaryRepository(db)
    entry = await repo.create(user_id=current_user.id, **payload.model_dump())
    result = await db.execute(
        select(DiaryEntry).options(selectinload(DiaryEntry.game))
        .where(DiaryEntry.id == entry.id)
    )
    return result.scalar_one()


@router.delete("/{entry_id}", status_code=204)
async def delete_entry(
    entry_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = DiaryRepository(db)
    await repo.delete(entry_id=entry_id, user_id=current_user.id)
