from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.activity import ActivityResponse, NotificationResponse
from app.repositories.activity import ActivityRepository
from app.repositories.user import UserRepository
from app.core.deps import get_current_user

router = APIRouter()


@router.get("/feed", response_model=list[ActivityResponse])
async def get_feed(
    page: int = Query(1, ge=1),
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    user_repo = UserRepository(db)
    following = await user_repo.get_following(str(current_user.id))
    user_ids = [current_user.id] + [u.id for u in following]
    repo = ActivityRepository(db)
    return await repo.get_feed(user_ids=user_ids, page=page)


@router.get("/notifications", response_model=list[NotificationResponse])
async def get_notifications(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ActivityRepository(db)
    return await repo.get_notifications(current_user.id)


@router.post("/notifications/read-all", status_code=204)
async def mark_all_read(db: AsyncSession = Depends(get_db), current_user=Depends(get_current_user)):
    repo = ActivityRepository(db)
    await repo.mark_all_read(current_user.id)
