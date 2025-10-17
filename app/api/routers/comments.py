from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.core.auth_deps import get_current_user, ensure_can_edit_comment
from app.models.comment import Comment
from app.models.news import News
from app.models.user import User

router = APIRouter(prefix="/comments", tags=["comments"])

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_comment(
    payload: dict,           
    user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
):
    news_id = payload.get("news_id")
    text = payload.get("text")
    if not news_id or not text:
        raise HTTPException(422, "news_id and text are required")

    if not session.get(News, news_id):
        raise HTTPException(404, "News not found")

    comment = Comment(news_id=news_id, author_id=user.id, text=text)
    session.add(comment)
    session.commit()
    session.refresh(comment)
    return {"id": comment.id, "text": comment.text, "author_id": user.id, "news_id": news_id}


@router.put("/{comment_id}")
def update_comment(
    comment_id: int,
    payload: dict,            
    comment: Comment = Depends(ensure_can_edit_comment),
    session: Session = Depends(get_session),
):
    if "text" in payload:
        comment.text = payload["text"]
    session.commit()
    return {"id": comment.id, "text": comment.text}


@router.delete("/{comment_id}")
def delete_comment(
    comment_id: int,
    comment: Comment = Depends(ensure_can_edit_comment),
    session: Session = Depends(get_session),
):
    session.delete(comment)
    session.commit()
    return {"ok": True}
