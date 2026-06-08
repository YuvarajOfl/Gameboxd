from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.list import GameListCreate, GameListResponse, AddToListRequest
from app.repositories.list import ListRepository
from app.core.deps import get_current_user

router = APIRouter()


@router.get("", response_model=list[GameListResponse])
async def get_my_lists(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ListRepository(db)
    return await repo.get_user_lists(current_user.id)


@router.post("", response_model=GameListResponse, status_code=201)
async def create_list(payload: GameListCreate, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ListRepository(db)
    return await repo.create(user_id=current_user.id, **payload.model_dump())


@router.get("/{list_id}", response_model=GameListResponse)
async def get_list(list_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = ListRepository(db)
    lst = await repo.get_by_id(list_id)
    if not lst:
        raise HTTPException(404, "List not found")
    return lst


@router.delete("/{list_id}", status_code=204)
async def delete_list(list_id: UUID, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ListRepository(db)
    lst = await repo.get_by_id(list_id)
    if not lst or lst.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")
    await repo.delete(list_id)


@router.post("/{list_id}/items", status_code=201)
async def add_to_list(list_id: UUID, payload: AddToListRequest, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ListRepository(db)
    lst = await repo.get_by_id(list_id)
    if not lst or lst.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")
    return await repo.add_item(list_id=list_id, game_id=payload.game_id, rank=payload.rank, note=payload.note)


@router.delete("/{list_id}/items/{game_id}", status_code=204)
async def remove_from_list(list_id: UUID, game_id: UUID, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ListRepository(db)
    lst = await repo.get_by_id(list_id)
    if not lst or lst.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")
    await repo.remove_item(list_id=list_id, game_id=game_id)
