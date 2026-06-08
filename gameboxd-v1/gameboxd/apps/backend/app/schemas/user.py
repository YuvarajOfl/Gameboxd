from uuid import UUID
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class UserResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    username: str
    email: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    is_admin: bool
    created_at: datetime


class UserPublicResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: UUID
    username: str
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    created_at: datetime


class UserUpdateRequest(BaseModel):
    username: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
