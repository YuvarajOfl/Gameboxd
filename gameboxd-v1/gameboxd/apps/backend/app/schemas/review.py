from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional


class ReviewUserSchema(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    username: str
    avatar_url: Optional[str] = None


class ReviewGameSchema(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    slug: str
    title: str
    cover_url: Optional[str] = None


class ReviewCreate(BaseModel):
    game_id: UUID
    body: str = Field(..., min_length=10, max_length=10000)
    rating: float | None = Field(None, ge=0.5, le=5.0)
    has_spoilers: bool = False


class ReviewResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    game_id: UUID
    user: Optional[ReviewUserSchema] = None
    game: Optional[ReviewGameSchema] = None
    body: str
    rating: float | None
    has_spoilers: bool
    likes_count: int
    comments_count: int
    created_at: datetime


class CommentCreate(BaseModel):
    body: str = Field(..., min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    user_id: UUID
    review_id: UUID
    body: str
    created_at: datetime
