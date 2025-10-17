from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.repositories.user_repo import UserRepository
from app.models import User
from app.schemas import UserCreate, UserUpdate

class UserService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.users = UserRepository(session)

    def create_user(self, data: UserCreate) -> User:
        if self.users.get_by_email(data.email):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="email already exists")

        user = User(
            name=data.name,
            email=data.email,
            avatar_url=data.avatar_url,
            is_verified_author=data.is_verified_author,
        )
        self.users.add(user)
        self.session.commit()
        self.session.refresh(user)
        return user

    def get_user(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if not user:
            raise HTTPException(status_code=404, detail="user not found")
        return user

    def list_users(self) -> list[User]:
        return list(self.users.list())

    def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user(user_id)

        if data.name is not None:
            user.name = data.name
        if data.avatar_url is not None:
            user.avatar_url = data.avatar_url
        if data.is_verified_author is not None:
            user.is_verified_author = data.is_verified_author

        self.session.commit()
        self.session.refresh(user)
        return user

    def delete_user(self, user_id: int) -> None:
        user = self.get_user(user_id)
        self.users.delete(user)
        self.session.commit()
