from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


class ActivityResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    user_id: UUID
    activity_type: str
    object_id: str
    object_type: str
    created_at: datetime


class NotificationResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    recipient_id: UUID
    actor_id: UUID | None
    notification_type: str
    object_id: str | None
    is_read: bool
    created_at: datetime
