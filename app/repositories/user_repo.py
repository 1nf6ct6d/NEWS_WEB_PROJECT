from typing import Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models import User

class UserRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.session.execute(select(User).where(User.email == email)).scalar_one_or_none()

    def list(self) -> Sequence[User]:
        return list(self.session.execute(select(User).order_by(User.id.desc())).scalars())

    def add(self, user: User) -> User:
        self.session.add(user)
        self.session.flush()
        return user

    def delete(self, user: User) -> None:
        self.session.delete(user)
