from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "gameboxd",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=["app.workers.tasks"],
)

celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    beat_schedule={
        "retrain-recommendations-nightly": {
            "task": "app.workers.tasks.retrain_recommendations",
            "schedule": 86400.0,  # every 24 hours
        },
        "sync-rawg-weekly": {
            "task": "app.workers.tasks.sync_rawg",
            "schedule": 604800.0,  # every 7 days
        },
    },
)
