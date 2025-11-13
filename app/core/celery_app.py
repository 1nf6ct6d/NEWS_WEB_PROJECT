from __future__ import annotations

from celery import Celery
from celery.schedules import crontab
from app.core.db import settings

celery_app = Celery("news_app")

celery_app.conf.broker_url = settings.redis_url
celery_app.conf.result_backend = settings.redis_url

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    broker_connection_retry_on_startup=True,
)

celery_app.conf.beat_schedule = {
    "send-weekly-digest-every-sunday": {
        "task": "app.tasks.notifications.send_weekly_digest",
        "schedule": crontab(hour=9, minute=0, day_of_week="sun"),
    },
}

celery_app.autodiscover_tasks(["app.tasks"])

__all__ = ("celery_app",)
