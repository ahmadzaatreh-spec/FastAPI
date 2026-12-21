from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import (
    require_admin,
    get_user_service,
)
from app.core.rate_limiter import user_rate_limit
from app.models.user import User
from app.schemas.user import (
    UserRead,
    UserUpdate,
    UserRoleUpdate,
)
from app.services.users import UserService


router = APIRouter(
    prefix="/admin/users",
    tags=["Admin - Users"],
    dependencies=[Depends(require_admin)]
)


@router.get(
    "/",
    response_model=list[UserRead],
    dependencies=[
        Depends(user_rate_limit("users_read", 60, 60))
    ]
)
def get_users(
    is_active: bool | None = None,
    service: UserService = Depends(get_user_service)
):
    return service.get_all(is_active)


@router.get(
    "/{user_id}",
    response_model=UserRead,
    dependencies=[
        Depends(user_rate_limit("users_read", 60, 60))
    ]
)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service)
):
    return service.get_by_id(user_id)


@router.patch(
    "/{user_id}",
    response_model=UserRead,
    dependencies=[
        Depends(user_rate_limit("users_write", 20, 60))
    ]
)
def update_user(
    user_id: int,
    data: UserUpdate,
    admin: User = Depends(require_admin),
    service: UserService = Depends(get_user_service)
):
    return service.update(user_id, data, admin.id)


@router.patch(
    "/{user_id}/role",
    response_model=UserRead,
    dependencies=[
        Depends(user_rate_limit("users_write", 20, 60))
    ]
)
def update_user_role(
    user_id: int,
    data: UserRoleUpdate,
    admin: User = Depends(require_admin),
    service: UserService = Depends(get_user_service)
):
    return service.update_role(user_id, data, admin.id)


@router.post(
    "/{user_id}/revoke-sessions",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(user_rate_limit("users_write", 20, 60))
    ]
)
def revoke_user_sessions(
    user_id: int,
    service: UserService = Depends(get_user_service)
):
    service.revoke_sessions(user_id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )