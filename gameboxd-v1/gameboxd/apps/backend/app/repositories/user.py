from uuid import UUID
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


class UserRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, user_id: str | UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id, User.deleted_at.is_(None)))
        return result.scalar_one_or_none()

    async def get_by_email(self, email: str) -> User | None:
        result = await self.db.execute(select(User).where(User.email == email, User.deleted_at.is_(None)))
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> User | None:
        result = await self.db.execute(select(User).where(User.username == username, User.deleted_at.is_(None)))
        return result.scalar_one_or_none()

    async def create(self, **kwargs) -> User:
        user = User(**kwargs)
        self.db.add(user)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def update(self, user_id: UUID, **kwargs) -> User:
        user = await self.get_by_id(user_id)
        for key, value in kwargs.items():
            setattr(user, key, value)
        await self.db.flush()
        await self.db.refresh(user)
        return user

    async def follow(self, follower_id: UUID, following_id: str) -> None:
        from app.models.social import Follow
        follow = Follow(follower_id=follower_id, following_id=following_id)
        self.db.add(follow)
        await self.db.flush()

    async def unfollow(self, follower_id: UUID, following_id: str) -> None:
        from app.models.social import Follow
        from sqlalchemy import delete
        await self.db.execute(
            delete(Follow).where(Follow.follower_id == follower_id, Follow.following_id == following_id)
        )

    async def get_followers(self, user_id: str) -> list[User]:
        from app.models.social import Follow
        result = await self.db.execute(
            select(User).join(Follow, Follow.follower_id == User.id).where(Follow.following_id == user_id)
        )
        return result.scalars().all()

    async def get_following(self, user_id: str) -> list[User]:
        from app.models.social import Follow
        result = await self.db.execute(
            select(User).join(Follow, Follow.following_id == User.id).where(Follow.follower_id == user_id)
        )
        return result.scalars().all()
