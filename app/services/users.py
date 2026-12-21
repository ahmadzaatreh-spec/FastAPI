from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User, Role
from app.repositories.users import UserRepository
from app.repositories.sessions import SessionRepository
from app.schemas.user import UserUpdate, UserRoleUpdate


class UserService:

    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.sessions = SessionRepository(db)

    def get_all(
        self, is_active: bool | None = None
    ) -> list[User]:

        if is_active is True:
            return self.users.get_active()

        if is_active is False:
            return self.users.get_inactive()

        return self.users.get_all()

    def get_by_id(self, user_id: int) -> User:

        user = self.users.get_by_id(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    def _get_for_update(self, user_id: int) -> User:

        user = self.users.get_for_update(user_id)

        if user is None:
            raise HTTPException(
                status_code=404,
                detail="User not found"
            )

        return user

    def _lock_admin_and_user(
        self,
        admin_id: int,
        user_id: int
    ) -> User:

        locked_users = {}

        for current_id in sorted({admin_id, user_id}):
            locked_users[current_id] = (
                self._get_for_update(current_id)
            )

        admin = locked_users[admin_id]

        if not admin.is_active or admin.role != Role.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="Admin access required"
            )

        return locked_users[user_id]

    def update(
        self,
        user_id: int,
        data: UserUpdate,
        admin_id: int
    ) -> User:

        user = self._lock_admin_and_user(
            admin_id,
            user_id
        )

        updates = data.model_dump(exclude_unset=True)

        if any(value is None for value in updates.values()):
            raise HTTPException(
                status_code=422,
                detail="Fields cannot be null"
            )

        if "name" in updates:
            name = updates["name"].strip()

            if len(name) < 2:
                raise HTTPException(
                    status_code=422,
                    detail="Invalid name"
                )

            updates["name"] = name

        if "email" in updates:
            email = updates["email"].lower()

            existing = self.users.get_by_email(email)

            if existing and existing.id != user_id:
                raise HTTPException(
                    status_code=409,
                    detail="Email already registered"
                )

            updates["email"] = email

        if (
            user_id == admin_id
            and updates.get("is_active") is False
        ):
            raise HTTPException(
                status_code=403,
                detail="You cannot disable your own account"
            )

        for field, value in updates.items():
            setattr(user, field, value)

        try:
            if not user.is_active:
                self.sessions.revoke_all(user.id)

            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="User data conflicts with an existing account"
            )

        self.db.refresh(user)

        return user

    def update_role(
        self,
        user_id: int,
        data: UserRoleUpdate,
        admin_id: int
    ) -> User:

        user = self._lock_admin_and_user(
            admin_id,
            user_id
        )

        if user_id == admin_id and data.role != Role.ADMIN:
            raise HTTPException(
                status_code=403,
                detail="You cannot remove your own admin role"
            )

        user.role = data.role

        self.db.commit()
        self.db.refresh(user)

        return user

    def revoke_sessions(self, user_id: int) -> None:

        user = self._get_for_update(user_id)

        self.sessions.revoke_all(user.id)

        self.db.commit()