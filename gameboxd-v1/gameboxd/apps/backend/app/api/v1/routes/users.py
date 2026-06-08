from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.db.session import get_db
from app.schemas.user import UserResponse, UserPublicResponse, UserUpdateRequest
from app.repositories.user import UserRepository
from app.core.deps import get_current_user

router = APIRouter()


@router.get("/me", response_model=UserResponse)
async def get_me(current_user=Depends(get_current_user)):
    return current_user


@router.patch("/me", response_model=UserResponse)
async def update_me(
    payload: UserUpdateRequest,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = UserRepository(db)
    return await repo.update(current_user.id, **payload.model_dump(exclude_none=True))


@router.get("/{username}", response_model=UserPublicResponse)
async def get_profile(username: str, db: AsyncSession = Depends(get_db)):
    repo = UserRepository(db)
    user = await repo.get_by_username(username)
    if not user:
        raise HTTPException(404, "User not found")
    return user


@router.post("/{user_id}/follow", status_code=204)
async def follow_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    if str(user_id) == str(current_user.id):
        raise HTTPException(400, "Cannot follow yourself")
    repo = UserRepository(db)
    await repo.follow(follower_id=current_user.id, following_id=user_id)


@router.delete("/{user_id}/follow", status_code=204)
async def unfollow_user(
    user_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = UserRepository(db)
    await repo.unfollow(follower_id=current_user.id, following_id=user_id)


@router.get("/{user_id}/followers", response_model=list[UserPublicResponse])
async def get_followers(user_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = UserRepository(db)
    return await repo.get_followers(str(user_id))


@router.get("/{user_id}/following", response_model=list[UserPublicResponse])
async def get_following(user_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = UserRepository(db)
    return await repo.get_following(str(user_id))
