from __future__ import annotations

from fastapi import Depends, HTTPException, status, Request
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.security import decode_token
from app.models.user import User, UserRole
from app.models.news import News
from app.models.comment import Comment

auth_scheme = HTTPBearer(auto_error=True)

def get_current_user(
    creds: HTTPAuthorizationCredentials = Depends(auth_scheme),
    session: Session = Depends(get_session),
) -> User:
    token = creds.credentials
    try:
        payload = decode_token(token)
    except Exception:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    if payload.get("type") != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not an access token")

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="No subject in token")

    user = session.get(User, int(user_id))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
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
