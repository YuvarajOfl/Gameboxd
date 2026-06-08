from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field


class ListItemResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    game_id: UUID
    rank: int
    note: str | None


class GameListCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    is_ranked: bool = False
    is_public: bool = True


class GameListResponse(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    user_id: UUID
    title: str
    description: str | None
    is_ranked: bool
    is_public: bool
    items_count: int
    created_at: datetime


class AddToListRequest(BaseModel):
    game_id: UUID
    rank: int = 0
    note: str | None = None
