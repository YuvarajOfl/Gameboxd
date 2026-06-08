from fastapi import APIRouter
from app.api.v1.routes import auth, users, games, reviews, diary, lists, activity, recommendations

router = APIRouter()
router.include_router(auth.router, prefix="/auth", tags=["auth"])
router.include_router(users.router, prefix="/users", tags=["users"])
router.include_router(games.router, prefix="/games", tags=["games"])
router.include_router(reviews.router, prefix="/reviews", tags=["reviews"])
router.include_router(diary.router, prefix="/diary", tags=["diary"])
router.include_router(lists.router, prefix="/lists", tags=["lists"])
router.include_router(activity.router, prefix="/activity", tags=["activity"])
router.include_router(recommendations.router, prefix="/recommendations", tags=["recommendations"])
