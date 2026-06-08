from typing import List, Optional, Tuple
from uuid import UUID
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.game import Game, Genre, Platform


class GameRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_slug(self, slug: str) -> Optional[Game]:
        result = await self.db.execute(
            select(Game)
            .where(Game.slug == slug)
            .options(selectinload(Game.genres), selectinload(Game.platforms))
        )
        return result.scalar_one_or_none()

    async def list(
        self,
        category: Optional[str] = None,
        genre: Optional[str] = None,
        platform: Optional[str] = None,
        q: Optional[str] = None,
        page: int = 1,
        page_size: int = 20,
    ) -> Tuple[List[Game], int]:
        query = select(Game).options(
            selectinload(Game.genres),
            selectinload(Game.platforms),
        )
        if q:
            query = query.where(Game.title.ilike(f"%{q}%"))
        if genre:
            query = query.join(Game.genres).where(Genre.slug == genre)
        if platform:
            query = query.join(Game.platforms).where(Platform.slug == platform)
        if category == "trending":
            query = query.order_by(Game.total_reviews.desc())
        elif category == "top-rated":
            query = query.order_by(Game.avg_rating.desc())
        else:
            query = query.order_by(Game.created_at.desc())

        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar()

        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        return result.scalars().all(), total

    async def search(self, q: str) -> List[Game]:
        result = await self.db.execute(
            select(Game).where(Game.title.ilike(f"%{q}%")).limit(10)
        )
        return result.scalars().all()

    async def get_similar(self, game_id: UUID) -> List[Game]:
        result = await self.db.execute(
            select(Game)
            .where(Game.id != game_id)
            .order_by(Game.avg_rating.desc())
            .limit(6)
        )
        return result.scalars().all()

    async def rate(self, user_id: UUID, game_id: UUID, score: float):
        from app.models.social import Rating
        existing = await self.db.execute(
            select(Rating).where(Rating.user_id == user_id, Rating.game_id == game_id)
        )
        rating = existing.scalar_one_or_none()
        if rating:
            rating.score = score
        else:
            rating = Rating(user_id=user_id, game_id=game_id, score=score)
            self.db.add(rating)
        await self.db.flush()
        return rating

    async def add_to_backlog(self, user_id: UUID, game_id: UUID):
        from app.models.social import Backlog
        entry = Backlog(user_id=user_id, game_id=game_id)
        self.db.add(entry)
        await self.db.flush()
        return entry