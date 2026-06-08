from uuid import UUID
from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from app.models.list import GameList, ListItem


class ListRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, **kwargs) -> GameList:
        lst = GameList(user_id=user_id, **kwargs)
        self.db.add(lst)
        await self.db.flush()
        await self.db.refresh(lst)
        return lst

    async def get_by_id(self, list_id: UUID) -> GameList | None:
        result = await self.db.execute(
            select(GameList).where(GameList.id == list_id).options(selectinload(GameList.items))
        )
        return result.scalar_one_or_none()

    async def get_user_lists(self, user_id: UUID) -> list[GameList]:
        result = await self.db.execute(
            select(GameList).where(GameList.user_id == user_id).order_by(GameList.created_at.desc())
        )
        return result.scalars().all()

    async def add_item(self, list_id: UUID, game_id: UUID, rank: int = 0, note: str | None = None) -> ListItem:
        item = ListItem(list_id=list_id, game_id=game_id, rank=rank, note=note)
        self.db.add(item)
        # Update count
        lst = await self.get_by_id(list_id)
        if lst:
            lst.items_count = lst.items_count + 1
        await self.db.flush()
        return item

    async def remove_item(self, list_id: UUID, game_id: UUID) -> None:
        await self.db.execute(
            delete(ListItem).where(ListItem.list_id == list_id, ListItem.game_id == game_id)
        )
        lst = await self.get_by_id(list_id)
        if lst and lst.items_count > 0:
            lst.items_count = lst.items_count - 1
        await self.db.flush()

    async def delete(self, list_id: UUID) -> None:
        await self.db.execute(delete(GameList).where(GameList.id == list_id))
