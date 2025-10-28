from __future__ import annotations

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.security import decode_token
from app.models.user import User, UserRole
from app.models.news import News
from app.models.comment import Comment

import logging
from app.core.cache import get_json, set_json, delete
from app.core.db import settings

def _user_to_safe_payload(u: User) -> dict:
    return {
        "id": u.id,
        "email": u.email,
        "name": u.name,
        "registered_at": u.registered_at.isoformat() if u.registered_at else None,
        "is_verified_author": u.is_verified_author,
        "avatar_url": u.avatar_url,
        "role": u.role.value if u.role else "user",
    }

auth_scheme = HTTPBearer(auto_error=True)

def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(auth_scheme),
    session: Session = Depends(get_session),
) -> User:
    log = logging.getLogger("auth")
    payload = decode_token(creds.credentials)
    if payload.get("type") != "access":
        raise HTTPException(status_code=401, detail="Not an access token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=401, detail="No subject in token")

    cache_key = f"user:{user_id}"
    cached = get_json(cache_key)
    if cached is not None:
        log.info("user cache: hit id=%s", user_id)
        user = session.get(User, int(user_id))
        if not user:
            delete(cache_key)
            raise HTTPException(status_code=401, detail="User not found")
        return user

    user = session.get(User, int(user_id))
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    set_json(cache_key, _user_to_safe_payload(user), ttl_seconds=settings.user_ttl_seconds)
    log.info("user cache: miss id=%s -> cached ttl=%s", user_id, settings.user_ttl_seconds)
    return user

def require_role(*roles: UserRole):
    def _checker(user: User = Depends(get_current_user)) -> User:
        if user.role == UserRole.admin or user.role in roles:
            return user
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Forbidden")
    return _checker

def resolve_news_or_404(news_id: int, session: Session = Depends(get_session)) -> News:
    news = session.get(News, news_id)
    if not news:
        raise HTTPException(status_code=404, detail="News not found")
    return news

def ensure_can_edit_news(
    news: News = Depends(resolve_news_or_404),
    user: User = Depends(get_current_user),
) -> News:
    if user.role == UserRole.admin or news.author_id == user.id:
        return news
    raise HTTPException(status_code=403, detail="You cannot edit this news")

def resolve_comment_or_404(comment_id: int, session: Session = Depends(get_session)) -> Comment:
    comment = session.get(Comment, comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

def ensure_can_edit_comment(
    comment: Comment = Depends(resolve_comment_or_404),
    user: User = Depends(get_current_user),
) -> Comment:
    if user.role == UserRole.admin or comment.author_id == user.id:
        return comment
    raise HTTPException(status_code=403, detail="You cannot edit this comment")
