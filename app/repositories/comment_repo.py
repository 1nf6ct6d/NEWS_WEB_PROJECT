from typing import Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import Comment

class CommentRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, comment_id: int) -> Comment | None:
        return self.session.get(Comment, comment_id)

    def list(self, news_id: int | None = None) -> Sequence[Comment]:
        stmt = select(Comment).order_by(Comment.id.desc())
        if news_id is not None:
            stmt = stmt.where(Comment.news_id == news_id)
        return list(self.session.execute(stmt).scalars())

    def add(self, item: Comment) -> Comment:
        self.session.add(item)
        self.session.flush()
        return item

    def delete(self, item: Comment) -> None:
        self.session.delete(item)
