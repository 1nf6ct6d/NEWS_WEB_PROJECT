from fastapi import Depends
from sqlalchemy.orm import Session
from app.core.db import get_session
from app.services.user_service import UserService
from app.services.news_service import NewsService
from app.services.comment_service import CommentService

def get_user_service(session: Session = Depends(get_session)) -> UserService:
    return UserService(session)

def get_news_service(session: Session = Depends(get_session)) -> NewsService:
    return NewsService(session)

def get_comment_service(session: Session = Depends(get_session)) -> CommentService:
    return CommentService(session)
