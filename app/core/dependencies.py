from datetime import datetime, timezone
from uuid import UUID

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.core.security import decode_access_token
from app.models.user import User, Role
from app.models.session import Session as UserSession
from app.repositories.users import UserRepository
from app.repositories.sessions import SessionRepository
from app.services.auth import AuthService
from app.services.registrations import RegistrationService
from app.services.users import UserService

bearer_scheme = HTTPBearer(auto_error=False)

def get_user_service(
    db: Session = Depends(get_db)
) -> UserService:
    return UserService(db)

def unauthorized() -> HTTPException:
    return HTTPException(
        status_code=401,
        detail="Invalid or expired authentication",
        headers={"WWW-Authenticate": "Bearer"}
    )


def get_auth_service(
    db: Session = Depends(get_db)
) -> AuthService:
    return AuthService(db)


def get_current_session(
    credentials: HTTPAuthorizationCredentials | None = Depends(
        bearer_scheme
    ),
    db: Session = Depends(get_db)
) -> UserSession:

    if credentials is None:
        raise unauthorized()

    payload = decode_access_token(credentials.credentials)

    if payload is None:
        raise unauthorized()

    try:
        user_id = int(payload["sub"])
        session_id = UUID(payload["jti"])

    except (KeyError, ValueError, TypeError):
        raise unauthorized()

    repository = SessionRepository(db)
    session = repository.get_by_id(session_id)

    if session is None:
        raise unauthorized()

    if session.user_id != user_id:
        raise unauthorized()

    if session.revoked_at is not None:
        raise unauthorized()

    if session.expires_at <= datetime.now(timezone.utc):
        raise unauthorized()

    return session


def get_current_user(
    session: UserSession = Depends(get_current_session),
    db: Session = Depends(get_db)
) -> User:

    repository = UserRepository(db)
    user = repository.get_by_id(session.user_id)

    if user is None:
        raise unauthorized()

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    return user


def require_admin(
    user: User = Depends(get_current_user)
) -> User:

    if user.role != Role.ADMIN:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return user


def get_registration_service(
    db: Session = Depends(get_db)
) -> RegistrationService:
    return RegistrationService(db)    