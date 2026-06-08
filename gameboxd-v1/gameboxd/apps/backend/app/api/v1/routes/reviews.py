from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.db.session import get_db
from app.schemas.review import ReviewCreate, ReviewResponse, CommentCreate, CommentResponse
from app.repositories.review import ReviewRepository
from app.core.deps import get_current_user, get_current_user_optional
from app.models.review import Review

router = APIRouter()


@router.get("", response_model=list[ReviewResponse])
async def list_reviews(
    game_id: UUID | None = Query(None),
    user_id: UUID | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    q = select(Review).options(
        selectinload(Review.user),
        selectinload(Review.game),
    ).where(Review.deleted_at.is_(None))

    if game_id:
        q = q.where(Review.game_id == game_id)
    if user_id:
        q = q.where(Review.user_id == user_id)

    q = q.order_by(Review.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    return result.scalars().all()


@router.post("", response_model=ReviewResponse, status_code=201)
async def create_review(
    payload: ReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = ReviewRepository(db)
    existing = await repo.get_by_user_and_game(current_user.id, payload.game_id)
    if existing:
        raise HTTPException(400, "You have already reviewed this game")
    review = await repo.create(user_id=current_user.id, **payload.model_dump())
    # Reload with relationships
    result = await db.execute(
        select(Review).options(selectinload(Review.user), selectinload(Review.game))
        .where(Review.id == review.id)
    )
    return result.scalar_one()


@router.get("/{review_id}", response_model=ReviewResponse)
async def get_review(review_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Review).options(selectinload(Review.user), selectinload(Review.game))
        .where(Review.id == review_id, Review.deleted_at.is_(None))
    )
    review = result.scalar_one_or_none()
    if not review:
        raise HTTPException(404, "Review not found")
    return review


@router.delete("/{review_id}", status_code=204)
async def delete_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = ReviewRepository(db)
    review = await repo.get_by_id(review_id)
    if not review or review.user_id != current_user.id:
        raise HTTPException(403, "Not allowed")
    await repo.soft_delete(review_id)


@router.post("/{review_id}/like", status_code=204)
async def like_review(
    review_id: UUID,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = ReviewRepository(db)
    await repo.toggle_like(user_id=current_user.id, review_id=review_id)


@router.post("/{review_id}/comments", response_model=CommentResponse, status_code=201)
async def add_comment(
    review_id: UUID,
    payload: CommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user=Depends(get_current_user),
):
    repo = ReviewRepository(db)
    return await repo.add_comment(
        user_id=current_user.id, review_id=review_id, body=payload.body
    )


@router.get("/{review_id}/comments", response_model=list[CommentResponse])
async def get_comments(review_id: UUID, db: AsyncSession = Depends(get_db)):
    repo = ReviewRepository(db)
    return await repo.get_comments(review_id)
