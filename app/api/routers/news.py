from __future__ import annotations

import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.auth_deps import get_current_user, ensure_can_edit_news
from app.models.user import User, UserRole
from app.models.news import News
from app.tasks.notifications import send_new_news_notifications
from app.core.cache import get_json, set_json, delete
from app.core.db import settings
from app.observability.metrics import NEWS_CREATED_TOTAL


router = APIRouter(prefix="/news", tags=["news"])


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_news(
    payload: dict, 
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    if not user.is_verified_author and user.role != UserRole.admin:
        raise HTTPException(status_code=403, detail="Only verified authors can create news")

    if "title" not in payload or "content" not in payload:
        raise HTTPException(422, "title and content are required")

    news = News(
        title=payload["title"],
        content=payload["content"],
        cover_url=payload.get("cover_url"),
        author_id=user.id,
    )
    session.add(news)
    session.commit()
    NEWS_CREATED_TOTAL.inc()
    delete(f"news:{news.id}")
    session.refresh(news)
    session.add(news)
    session.commit()
    delete(f"news:{news.id}")
    session.refresh(news)

    send_new_news_notifications.delay(news.id)
    return {"id": news.id, "title": news.title, "author_id": news.author_id}


@router.get("/{news_id}")
def get_news_item(
    news_id: int,
    session: Session = Depends(get_session),
    user: User = Depends(get_current_user),
):
    log = logging.getLogger("news")
    cache_key = f"news:{news_id}"
    cached = get_json(cache_key)
    if cached is not None:
        log.info("news fetch: cache_hit=true id=%s", news_id)
        return cached

    news = session.get(News, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")

    payload = {
        "id": news.id,
        "title": news.title,
        "content": news.content,
        "cover_url": news.cover_url,
        "author_id": news.author_id,
        "published_at": news.published_at.isoformat() if news.published_at else None,
    }
    set_json(cache_key, payload, ttl_seconds=settings.news_ttl_seconds)
    log.info("news fetch: cache_hit=false id=%s -> cached ttl=%s", news_id, settings.news_ttl_seconds)
    return payload


@router.put("/{news_id}")
def update_news(
    news_id: int,
    payload: dict,
    news: News = Depends(ensure_can_edit_news),  
    session: Session = Depends(get_session),
):
    if "title" in payload:
        news.title = payload["title"]
    if "content" in payload:
        news.content = payload["content"]
    if "cover_url" in payload:
        news.cover_url = payload["cover_url"]
    session.commit()
    delete(f"news:{news.id}")
    return {"id": news.id, "title": news.title}


@router.delete("/{news_id}")
def delete_news(
    news_id: int,
    news: News = Depends(ensure_can_edit_news),  
    session: Session = Depends(get_session),
):
    session.delete(news)
    session.commit()
    delete(f"news:{news_id}")
    return {"ok": True}
