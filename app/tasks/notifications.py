from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.celery_app import celery_app
from app.core.db import SessionLocal
from app.core.cache import redis_client
from app.models.user import User
from app.models.news import News

from app.observability.metrics import (
    NEWS_NOTIFICATIONS_SENT_TOTAL,
    NEWS_NOTIFICATIONS_FAILED_TOTAL,
)


logger = logging.getLogger("notifications")

if not logger.handlers:
    _handler = logging.FileHandler("notifications.log")
    _formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s - %(message)s"
    )
    _handler.setFormatter(_formatter)
    logger.addHandler(_handler)
    logger.setLevel(logging.INFO)


def _get_session() -> Session:
    return SessionLocal()


def _mark_idempotent(
    key: str,
    member: str,
    ttl_seconds: int = 60 * 60 * 24 * 30,
) -> bool:
    added = redis_client.sadd(key, member)
    if added:
        redis_client.expire(key, ttl_seconds)
        return True
    return False


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,  
    retry_kwargs={"max_retries": 5},
)
def send_new_news_notifications(self, news_id: int) -> None:
    session = _get_session()
    try:
        news: News | None = session.get(News, news_id)
        if news is None:
            logger.warning("send_new_news_notifications: news %s not found", news_id)
            return

        users = session.scalars(select(User)).all()
        if not users:
            logger.info(
                "send_new_news_notifications: no users to notify for news %s",
                news_id,
            )
            return

        for user in users:
            key = f"notif:new_news:{news_id}"
            member = str(user.id)
            if not _mark_idempotent(key, member):
                continue

            logger.info(
                "NEW_NEWS user_id=%s email=%s news_id=%s title=%r",
                user.id,
                user.email,
                news.id,
                news.title,
            )

            NEWS_NOTIFICATIONS_SENT_TOTAL.inc()

    except Exception:
        NEWS_NOTIFICATIONS_FAILED_TOTAL.inc()
        raise
    finally:
        session.close()


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5},
)
def send_weekly_digest(self) -> None:
    session = _get_session()
    try:
        now = datetime.now(timezone.utc)
        week_ago = now - timedelta(days=7)

        news_items = session.scalars(
            select(News)
            .where(News.published_at >= week_ago)
            .order_by(News.published_at)
        ).all()

        users = session.scalars(select(User)).all()

        if not news_items or not users:
            logger.info(
                "send_weekly_digest: nothing to send (news=%s, users=%s)",
                len(news_items),
                len(users),
            )
            return

        titles = [f"{n.id}:{n.title}" for n in news_items]
        digest_str = "; ".join(titles)

        iso_year, iso_week, _ = now.isocalendar()
        batch_key = f"notif:weekly_digest:{iso_year}:{iso_week}"

        for user in users:
            member = str(user.id)
            if not _mark_idempotent(
                batch_key,
                member,
                ttl_seconds=60 * 60 * 24 * 60,
            ):
                continue

            logger.info(
                "WEEKLY_DIGEST user_id=%s email=%s week=%s-%s items=%s digest=%s",
                user.id,
                user.email,
                iso_year,
                iso_week,
                len(news_items),
                digest_str,
            )
    finally:
        session.close()
