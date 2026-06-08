from uuid import UUID
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.review import Review, Comment, Like


class ReviewRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> Review:
        review = Review(**kwargs)
        self.db.add(review)
        await self.db.flush()
        await self.db.refresh(review)
        return review

    async def get_by_id(self, review_id: UUID) -> Review | None:
        result = await self.db.execute(select(Review).where(Review.id == review_id, Review.deleted_at.is_(None)))
        return result.scalar_one_or_none()

    async def get_by_user_and_game(self, user_id: UUID, game_id: UUID) -> Review | None:
        result = await self.db.execute(
            select(Review).where(Review.user_id == user_id, Review.game_id == game_id, Review.deleted_at.is_(None))
        )
        return result.scalar_one_or_none()

    async def soft_delete(self, review_id: UUID) -> None:
        review = await self.get_by_id(review_id)
        if review:
            review.deleted_at = datetime.now(timezone.utc)
            await self.db.flush()

    async def toggle_like(self, user_id: UUID, review_id: UUID) -> None:
        result = await self.db.execute(select(Like).where(Like.user_id == user_id, Like.review_id == review_id))
        like = result.scalar_one_or_none()
        if like:
            await self.db.delete(like)
            await self.db.execute(
                Review.__table__.update().where(Review.id == review_id).values(likes_count=Review.likes_count - 1)
            )
        else:
            self.db.add(Like(user_id=user_id, review_id=review_id))
            await self.db.execute(
                Review.__table__.update().where(Review.id == review_id).values(likes_count=Review.likes_count + 1)
            )
        await self.db.flush()

    async def add_comment(self, user_id: UUID, review_id: UUID, body: str) -> Comment:
        comment = Comment(user_id=user_id, review_id=review_id, body=body)
        self.db.add(comment)
        await self.db.flush()
        await self.db.refresh(comment)
        return comment

    async def get_comments(self, review_id: UUID) -> list[Comment]:
        result = await self.db.execute(
            select(Comment).where(Comment.review_id == review_id, Comment.deleted_at.is_(None)).order_by(Comment.created_at)
        )
        return result.scalars().all()
