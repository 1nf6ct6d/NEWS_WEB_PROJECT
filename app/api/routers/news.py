from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.auth_deps import get_current_user, ensure_can_edit_news
from app.models.user import User, UserRole
from app.models.news import News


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
    session.refresh(news)
    return {"id": news.id, "title": news.title, "author_id": news.author_id}


@router.get("/{news_id}")
def get_news_item(
    news_id: int,
    session: Session = Depends(get_session),
):
    obj = session.get(News, news_id)
    if not obj:
        raise HTTPException(404, "News not found")
    return {
        "id": obj.id,
        "title": obj.title,
        "content": obj.content,
        "author_id": obj.author_id,
        "published_at": obj.published_at,
        "cover_url": obj.cover_url,
    }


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
    return {"id": news.id, "title": news.title}


@router.delete("/{news_id}")
def delete_news(
    news_id: int,
    news: News = Depends(ensure_can_edit_news),  
    session: Session = Depends(get_session),
):
    session.delete(news)
    session.commit()
    return {"ok": True}
