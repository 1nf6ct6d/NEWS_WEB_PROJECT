from typing import Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import News

class NewsRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, news_id: int) -> News | None:
        return self.session.get(News, news_id)

    def list(self, author_id: int | None = None) -> Sequence[News]:
        stmt = select(News).order_by(News.id.desc())
        if author_id is not None:
            stmt = stmt.where(News.author_id == author_id)
        return list(self.session.execute(stmt).scalars())

    def add(self, item: News) -> News:
        self.session.add(item)
        self.session.flush()
        return item

    def delete(self, item: News) -> None:
        self.session.delete(item)
