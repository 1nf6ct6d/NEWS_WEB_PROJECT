from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models import Comment, User, News
from app.schemas import CommentCreate, CommentUpdate

class CommentService:
    def __init__(self, session: Session):
        self.session = session

    def create_comment(self, payload: CommentCreate) -> Comment:
        news = self.session.get(News, payload.news_id)
        if not news:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="news not found")

        author = self.session.get(User, payload.author_id)
        if not author:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="author not found")

        comment = Comment(
            text=payload.text,
            news_id=payload.news_id,
            author_id=payload.author_id,
        )
        self.session.add(comment)
        self.session.commit()
        self.session.refresh(comment)
        return comment

    def list_comments(self, news_id: int | None = None) -> list[Comment]:
        q = self.session.query(Comment)
        if news_id is not None:
            q = q.filter(Comment.news_id == news_id)
        return q.order_by(Comment.published_at.desc()).all()

    def get_comment(self, comment_id: int) -> Comment:
        comment = self.session.get(Comment, comment_id)
        if not comment:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="comment not found")
        return comment

    def update_comment(self, comment_id: int, payload: CommentUpdate) -> Comment:
        comment = self.get_comment(comment_id)
        if payload.text is not None:
            comment.text = payload.text
        self.session.commit()
        self.session.refresh(comment)
        return comment

    def delete_comment(self, comment_id: int) -> None:
        comment = self.get_comment(comment_id)
        self.session.delete(comment)
        self.session.commit()
