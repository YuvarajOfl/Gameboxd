from fastapi import APIRouter, Depends, Query
from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.game import GameResponse
from app.core.deps import get_current_user

router = APIRouter()


@router.get("", response_model=list[GameResponse])
async def get_recommendations(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    """
    Simple collaborative-filtering stub:
    Returns top-rated games the user has NOT yet rated/logged.
    Full ML model wired in Segment 6.
    """
    from app.models.game import Game
    from app.models.social import Rating
    from sqlalchemy.orm import selectinload

    # Games the user already rated
    rated = await db.execute(
        select(Rating.game_id).where(Rating.user_id == current_user.id)
    )
    rated_ids = {r[0] for r in rated.fetchall()}

    # Top rated games not in that set
    query = (
        select(Game)
        .options(selectinload(Game.genres), selectinload(Game.platforms))
        .order_by(Game.avg_rating.desc())
        .limit(limit * 3)
    )
    result = await db.execute(query)
    all_games = result.scalars().all()
    recs = [g for g in all_games if g.id not in rated_ids][:limit]
    return recs
