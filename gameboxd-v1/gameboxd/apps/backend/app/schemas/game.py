from uuid import UUID
from typing import Optional
from pydantic import BaseModel, computed_field


class GenreSchema(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    name: str
    slug: str


class PlatformSchema(BaseModel):
    model_config = {"from_attributes": True}
    id: UUID
    name: str
    slug: str


class GameResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    slug: str
    title: str
    cover_url: Optional[str] = None
    hero_url: Optional[str] = None
    description: Optional[str] = None
    release_year: Optional[int] = None
    avg_rating: float
    total_reviews: int
    total_played: int
    genres: list[GenreSchema] = []
    platforms: list[PlatformSchema] = []


class GameListResponse(BaseModel):
    items: list[GameResponse]
    total: int
    page: int
    page_size: int
    has_next: bool
