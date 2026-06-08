from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.game import GameResponse, GameListResponse
from app.repositories.game import GameRepository
from app.core.deps import get_current_user_optional, get_current_user

router = APIRouter()


@router.get("/search", response_model=list[GameResponse])
async def search_games(
    q: str = Query(..., min_length=2),
    db: AsyncSession = Depends(get_db),
):
    repo = GameRepository(db)
    return await repo.search(q)


@router.get("", response_model=GameListResponse)
async def list_games(
    category: str | None = Query(None),
    genre: str | None = Query(None),
    platform: str | None = Query(None),
    q: str | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    repo = GameRepository(db)
    items, total = await repo.list(
        category=category, genre=genre, platform=platform,
        q=q, page=page, page_size=page_size,
    )
    return GameListResponse(
        items=items, total=total, page=page,
        page_size=page_size, has_next=(page * page_size) < total,
    )


@router.get("/{slug}", response_model=GameResponse)
async def get_game(slug: str, db: AsyncSession = Depends(get_db)):
    repo = GameRepository(db)
    game = await repo.get_by_slug(slug)
    if not game:
        raise HTTPException(status_code=404, detail="Game not found")
    return game


@router.get("/{game_id}/similar", response_model=list[GameResponse])
async def get_similar(game_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = GameRepository(db)
    return await repo.get_similar(game_id)


@router.post("/{game_id}/rate")
async def rate_game(
    game_id: UUID,
    score: float = Query(..., ge=0.5, le=5.0),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = GameRepository(db)
    return await repo.rate(user_id=current_user.id, game_id=game_id, score=score)


@router.post("/{game_id}/backlog")
async def add_to_backlog(
    game_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = GameRepository(db)
    return await repo.add_to_backlog(user_id=current_user.id, game_id=game_id)
