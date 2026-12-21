from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


class UserRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(
            select(User).where(User.email == email)
        )

    def get_all(self) -> list[User]:
        return list(
            self.db.scalars(select(User)).all()
        )

    def get_active(self) -> list[User]:
        return list(
            self.db.scalars(
                select(User).where(User.is_active.is_(True))
            ).all()
        )

    def get_inactive(self) -> list[User]:
        return list(
            self.db.scalars(
                select(User).where(User.is_active.is_(False))
            ).all()
        )

    def get_for_update(self, user_id: int) -> User | None:
        return self.db.scalar(
            select(User)
            .where(User.id == user_id)
            .with_for_update()
            .execution_options(populate_existing=True)
        )

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.flush()
        return user