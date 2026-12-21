from fastapi import APIRouter, Depends, status

from app.core.dependencies import (
    get_auth_service,
    get_current_session,
    get_current_user,
)
from app.core.rate_limiter import (
    check_rate_limit,
    rate_limit,
    user_rate_limit,
)
from app.models.user import User
from app.models.session import Session as UserSession
from app.services.auth import AuthService
from app.schemas.auth import (
    SignupRequest,
    LoginRequest,
    TokenResponse,
    MessageResponse,
)
from app.schemas.user import UserRead


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.post(
    "/signup",
    response_model=MessageResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[
        Depends(rate_limit("signup_ip", 30, 60))
    ]
)
def signup(
    data: SignupRequest,
    service: AuthService = Depends(get_auth_service)
):
    check_rate_limit(
        scope="signup_email",
        identifier=data.email,
        limit=3,
        window=600,
    )

    return service.signup(data)


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[
        Depends(rate_limit("login_ip", 100, 60))
    ]
)
def login(
    data: LoginRequest,
    service: AuthService = Depends(get_auth_service)
):
    check_rate_limit(
        scope="login_email",
        identifier=data.email,
        limit=5,
        window=60,
    )

    return service.login(data)


@router.post(
    "/logout",
    response_model=MessageResponse
)
def logout(
    session: UserSession = Depends(get_current_session),
    service: AuthService = Depends(get_auth_service)
):
    return service.logout(session.id)


@router.get(
    "/me",
    response_model=UserRead,
    dependencies=[
        Depends(
            user_rate_limit("profile_user", 120, 60)
        )
    ]
)
def get_profile(
    user: User = Depends(get_current_user)
):
    return user