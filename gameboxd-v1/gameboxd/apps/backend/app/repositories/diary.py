from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.diary import DiaryEntry


class DiaryRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> DiaryEntry:
        entry = DiaryEntry(**kwargs)
        self.db.add(entry)
        await self.db.flush()
        await self.db.refresh(entry)
        return entry

    async def get_user_diary(self, user_id: UUID, page=1, page_size=20) -> list[DiaryEntry]:
        result = await self.db.execute(
            select(DiaryEntry)
            .where(DiaryEntry.user_id == user_id)
            .order_by(DiaryEntry.played_on.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return result.scalars().all()

    async def delete(self, entry_id: UUID, user_id: UUID) -> None:
        await self.db.execute(
            delete(DiaryEntry).where(DiaryEntry.id == entry_id, DiaryEntry.user_id == user_id)
        )
