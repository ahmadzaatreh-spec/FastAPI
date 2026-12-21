from datetime import datetime, timedelta, timezone
from uuid import UUID

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import JWT_EXPIRATION_MINUTES
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
)
from app.models.registration_request import (
    RegistrationRequest,
    RegistrationStatus,
)
from app.models.session import Session as UserSession
from app.repositories.users import UserRepository
from app.repositories.registrations import RegistrationRepository
from app.repositories.sessions import SessionRepository
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    MessageResponse,
)


DUMMY_PASSWORD_HASH = hash_password(
    "dummy-password-for-timing-protection"
)


class AuthService:

    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.registrations = RegistrationRepository(db)
        self.sessions = SessionRepository(db)

    def signup(self, data: SignupRequest) -> MessageResponse:

        if self.users.get_by_email(data.email):
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        if self.registrations.get_pending_by_email(data.email):
            raise HTTPException(
                status_code=409,
                detail="Registration request already pending"
            )

        registration = RegistrationRequest(
            name=data.name,
            email=data.email,
            password_hash=hash_password(data.password),
            status=RegistrationStatus.PENDING
        )

        try:
            self.registrations.create(registration)
            self.db.commit()

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Registration request conflicts with existing data"
            )

        return MessageResponse(
            message="Registration submitted. Waiting for admin approval."
        )

    def login(self, data: LoginRequest) -> TokenResponse:

        user = self.users.get_by_email(data.email)

        password_hash = (
            user.password_hash
            if user is not None
            else DUMMY_PASSWORD_HASH
        )

        password_valid = verify_password(
            data.password,
            password_hash
        )

        if user is None or not password_valid:
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"}
            )

        user = self.users.get_for_update(user.id)

        if (
            user is None
            or user.email != data.email
            or user.password_hash != password_hash
        ):
            raise HTTPException(
                status_code=401,
                detail="Invalid email or password",
                headers={"WWW-Authenticate": "Bearer"}
            )

        if not user.is_active:
            raise HTTPException(
                status_code=403,
                detail="Account is inactive"
            )

        session = UserSession(
            user_id=user.id,
            expires_at=datetime.now(timezone.utc)
            + timedelta(minutes=JWT_EXPIRATION_MINUTES)
        )

        self.sessions.create(session)

        token = create_access_token(
            user_id=user.id,
            session_id=session.id
        )

        self.db.commit()

        return TokenResponse(access_token=token)

    def logout(self, session_id: UUID) -> MessageResponse:

        session = self.sessions.get_by_id(session_id)

        if session and session.revoked_at is None:
            self.sessions.revoke(session)
            self.db.commit()

        return MessageResponse(
            message="Logged out successfully"
        )