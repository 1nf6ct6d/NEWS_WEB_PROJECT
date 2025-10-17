from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db import get_db
from app import models, schemas

router = APIRouter(prefix="/news", tags=["news"])

def ensure_author_verified(db: Session, author_id: int):
    author = db.get(models.User, author_id)
    if not author:
        raise HTTPException(404, "Author user not found")
    if not author.is_verified_author:
        raise HTTPException(403, "Only verified authors can create news")
    return author

@router.post("/", response_model=schemas.NewsOut, status_code=status.HTTP_201_CREATED)
def create_news(payload: schemas.NewsCreate, db: Session = Depends(get_db)):
    ensure_author_verified(db, payload.author_id)
    news = models.News(title=payload.title, content=payload.content, cover_url=payload.cover_url, author_id=payload.author_id)
    db.add(news)
    db.commit()
    db.refresh(news)
    return news

@router.get("/", response_model=List[schemas.NewsOut])
def list_news(author_id: Optional[int] = None, db: Session = Depends(get_db)):
    q = db.query(models.News)
    if author_id is not None:
        q = q.filter(models.News.author_id == author_id)
    return q.order_by(models.News.published_at.desc()).all()

@router.get("/{news_id}", response_model=schemas.NewsOut)
def get_news(news_id: int, db: Session = Depends(get_db)):
    news = db.get(models.News, news_id)
    if not news:
        raise HTTPException(404, "News not found")
    return news

@router.patch("/{news_id}", response_model=schemas.NewsOut)
def update_news(news_id: int, payload: schemas.NewsUpdate, db: Session = Depends(get_db)):
    news = db.get(models.News, news_id)
    if not news:
        raise HTTPException(404, "News not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(news, k, v)
    db.add(news)
    db.commit()
    db.refresh(news)
    return news

@router.delete("/{news_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_news(news_id: int, db: Session = Depends(get_db)):
    news = db.get(models.News, news_id)
    if not news:
        raise HTTPException(404, "News not found")
    db.delete(news)
    db.commit()
    return None
