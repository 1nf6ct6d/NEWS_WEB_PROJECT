from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.news_repo import NewsRepository
from app.repositories.user_repo import UserRepository
from app.models import News
from app.schemas import NewsCreate, NewsUpdate

class NewsService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.news_repo = NewsRepository(session)
        self.user_repo = UserRepository(session)

    def create_news(self, data: NewsCreate) -> News:
        author = self.user_repo.get(data.author_id)
        if not author:
            raise HTTPException(status_code=404, detail="author not found")
        if not author.is_verified_author:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="Only verified authors can create news")

        item = News(
            title=data.title,
            content=data.content,
            cover_url=data.cover_url,
            author_id=data.author_id,
        )
        self.news_repo.add(item)
        self.session.commit()
        self.session.refresh(item)
        return item

    def get_news(self, news_id: int) -> News:
        item = self.news_repo.get(news_id)
        if not item:
            raise HTTPException(status_code=404, detail="news not found")
        return item

    def list_news(self, author_id: int | None = None) -> list[News]:
        return list(self.news_repo.list(author_id=author_id))

    def update_news(self, news_id: int, data: NewsUpdate) -> News:
        item = self.get_news(news_id)

        if data.title is not None:
            item.title = data.title
        if data.content is not None:
            item.content = data.content
        if data.cover_url is not None:
            item.cover_url = data.cover_url

        self.session.commit()
        self.session.refresh(item)
        return item

    def delete_news(self, news_id: int) -> None:
        item = self.get_news(news_id)
        self.news_repo.delete(item)
        self.session.commit()
