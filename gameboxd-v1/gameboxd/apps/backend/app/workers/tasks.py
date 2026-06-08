from app.workers.celery_app import celery_app
import structlog

log = structlog.get_logger()


@celery_app.task(name="app.workers.tasks.retrain_recommendations")
def retrain_recommendations():
    """Retrain the collaborative filtering model nightly."""
    log.info("Starting recommendation model retraining")
    # Import here to avoid circular imports
    from services.recommendation.app.engine import RecommendationEngine
    import asyncio
    engine = RecommendationEngine()
    asyncio.run(engine.train())
    log.info("Recommendation model retrained successfully")


@celery_app.task(name="app.workers.tasks.sync_rawg")
def sync_rawg():
    """Sync new/updated games from RAWG API."""
    log.info("Starting RAWG sync")
    import subprocess
    subprocess.run(["python", "-m", "scripts.seed_games"], check=True)
    log.info("RAWG sync complete")


@celery_app.task(name="app.workers.tasks.send_notification_email")
def send_notification_email(recipient_email: str, subject: str, body: str):
    """Send email via Resend API."""
    import httpx
    from app.core.config import settings
    if not settings.RESEND_API_KEY:
        log.warning("RESEND_API_KEY not set, skipping email")
        return
    httpx.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {settings.RESEND_API_KEY}"},
        json={"from": "Gameboxd <noreply@gameboxd.com>", "to": recipient_email, "subject": subject, "html": body},
    )


@celery_app.task(name="app.workers.tasks.update_game_stats")
def update_game_stats(game_id: str):
    """Recalculate avg_rating and total_reviews for a game after new review."""
    import asyncio
    from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
    from sqlalchemy import select, func
    from app.core.config import settings
    from app.models.review import Review
    from app.models.game import Game

    async def _update():
        engine = create_async_engine(settings.DATABASE_URL)
        session_maker = async_sessionmaker(engine, expire_on_commit=False)
        async with session_maker() as db:
            result = await db.execute(
                select(func.avg(Review.rating), func.count(Review.id))
                .where(Review.game_id == game_id, Review.deleted_at.is_(None), Review.rating.isnot(None))
            )
            avg, count = result.one()
            game = await db.get(Game, game_id)
            if game:
                game.avg_rating = round(float(avg or 0), 2)
                game.total_reviews = count or 0
                await db.commit()
        await engine.dispose()

    asyncio.run(_update())
