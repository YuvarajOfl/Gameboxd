from uuid import UUID
from datetime import date, datetime
from typing import Optional, Literal
from pydantic import BaseModel


class DiaryGameSchema(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    slug: str
    title: str
    cover_url: Optional[str] = None


class DiaryEntryCreate(BaseModel):
    game_id: UUID
    played_on: date
    hours_played: Optional[int] = None
    platform: Optional[str] = None
    is_replay: bool = False
    is_completed: bool = False
    play_mode: Literal["solo", "co-op", "multiplayer"] = "solo"


class DiaryEntryResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    game_id: UUID
    game: Optional[DiaryGameSchema] = None
    played_on: date
    hours_played: Optional[int] = None
    platform: Optional[str] = None
    is_replay: bool
    is_completed: bool
    play_mode: str
    created_at: datetime
