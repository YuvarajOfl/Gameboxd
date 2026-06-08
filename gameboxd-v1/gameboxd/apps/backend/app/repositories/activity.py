from uuid import UUID
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.activity import Activity, Notification


class ActivityRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, user_id: UUID, activity_type: str, object_id: str, object_type: str, metadata: dict = {}) -> Activity:
        act = Activity(user_id=user_id, activity_type=activity_type, object_id=str(object_id), object_type=object_type, metadata_=metadata)
        self.db.add(act)
        await self.db.flush()
        return act

    async def get_feed(self, user_ids: list[UUID], page: int = 1, page_size: int = 20) -> list[Activity]:
        result = await self.db.execute(
            select(Activity)
            .where(Activity.user_id.in_(user_ids))
            .order_by(Activity.created_at.desc())
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        return result.scalars().all()

    async def get_notifications(self, user_id: UUID) -> list[Notification]:
        result = await self.db.execute(
            select(Notification)
            .where(Notification.recipient_id == user_id)
            .order_by(Notification.created_at.desc())
            .limit(50)
        )
        return result.scalars().all()

    async def mark_all_read(self, user_id: UUID) -> None:
        await self.db.execute(
            update(Notification)
            .where(Notification.recipient_id == user_id, Notification.is_read == False)
            .values(is_read=True)
        )

    async def create_notification(self, recipient_id: UUID, actor_id: UUID | None,
                                   notification_type: str, object_id: str | None = None,
                                   object_type: str | None = None) -> Notification:
        n = Notification(recipient_id=recipient_id, actor_id=actor_id,
                         notification_type=notification_type, object_id=object_id, object_type=object_type)
        self.db.add(n)
        await self.db.flush()
        return n
