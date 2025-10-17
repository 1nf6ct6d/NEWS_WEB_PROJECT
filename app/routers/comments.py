from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app import models, schemas

router = APIRouter(prefix="/comments", tags=["comments"])

@router.post("/", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(payload: schemas.CommentCreate, db: Session = Depends(get_db)):
    news = db.get(models.News, payload.news_id)
    if not news:
        raise HTTPException(404, "News not found")
    author = db.get(models.User, payload.author_id)
    if not author:
        raise HTTPException(404, "Comment author not found")
    comment = models.Comment(text=payload.text, news_id=payload.news_id, author_id=payload.author_id)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@router.get("/", response_model=List[schemas.CommentOut])
def list_comments(news_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(models.Comment)
    if news_id is not None:
        q = q.filter(models.Comment.news_id == news_id)
    return q.order_by(models.Comment.published_at.desc()).all()

@router.get("/{comment_id}", response_model=schemas.CommentOut)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(404, "Comment not found")
    return comment

@router.patch("/{comment_id}", response_model=schemas.CommentOut)
def update_comment(comment_id: int, payload: schemas.CommentUpdate, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(404, "Comment not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(comment, k, v)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment

@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    comment = db.get(models.Comment, comment_id)
    if not comment:
        raise HTTPException(404, "Comment not found")
    db.delete(comment)
    db.commit()
    return None
