from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import update
from sqlalchemy.orm import Session

from app.models.session import Session as UserSession


class SessionRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self, session_id: UUID
    ) -> UserSession | None:
        return self.db.get(
            UserSession, session_id
        )

    def create(
        self, session: UserSession
    ) -> UserSession:

        self.db.add(session)
        self.db.flush()
        return session

    def revoke(self, session: UserSession) -> None:
        session.revoked_at = datetime.now(timezone.utc)
        self.db.flush()

    def revoke_all(self, user_id: int) -> None:
        self.db.execute(
            update(UserSession)
            .where(
                UserSession.user_id == user_id,
                UserSession.revoked_at.is_(None),
            )
            .values(
                revoked_at=datetime.now(timezone.utc)
            )
        )