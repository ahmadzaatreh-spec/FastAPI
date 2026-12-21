from fastapi import APIRouter, Depends, Response, status

from app.core.dependencies import (
    require_admin,
    get_registration_service,
)
from app.core.rate_limiter import user_rate_limit
from app.models.user import User
from app.models.registration_request import RegistrationStatus
from app.schemas.registration import (
    RegistrationRead,
    RegistrationReject,
)
from app.services.registrations import RegistrationService


router = APIRouter(
    prefix="/admin/registrations",
    tags=["Admin - Registrations"],
    dependencies=[Depends(require_admin)]
)


@router.get(
    "/",
    response_model=list[RegistrationRead],
    dependencies=[
        Depends(user_rate_limit("registrations_read", 60, 60))
    ]
)
def get_registrations(
    status: RegistrationStatus | None = None,
    service: RegistrationService = Depends(get_registration_service)
):
    return service.get_all(status)


@router.get(
    "/{request_id}",
    response_model=RegistrationRead,
    dependencies=[
        Depends(user_rate_limit("registrations_read", 60, 60))
    ]
)
def get_registration(
    request_id: int,
    service: RegistrationService = Depends(get_registration_service)
):
    return service.get_by_id(request_id)


@router.patch(
    "/{request_id}/confirm",
    response_model=RegistrationRead,
    dependencies=[
        Depends(user_rate_limit("registrations_write", 20, 60))
    ]
)
def confirm_registration(
    request_id: int,
    admin: User = Depends(require_admin),
    service: RegistrationService = Depends(get_registration_service)
):
    return service.confirm(request_id, admin.id)


@router.patch(
    "/{request_id}/reject",
    response_model=RegistrationRead,
    dependencies=[
        Depends(user_rate_limit("registrations_write", 20, 60))
    ]
)
def reject_registration(
    request_id: int,
    data: RegistrationReject | None = None,
    admin: User = Depends(require_admin),
    service: RegistrationService = Depends(get_registration_service)
):
    return service.reject(
        request_id,
        admin.id,
        data.reason if data else None
    )


@router.delete(
    "/{request_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[
        Depends(user_rate_limit("registrations_write", 20, 60))
    ]
)
def delete_registration(
    request_id: int,
    admin: User = Depends(require_admin),
    service: RegistrationService = Depends(get_registration_service)
):
    service.delete(request_id, admin.id)

    return Response(
        status_code=status.HTTP_204_NO_CONTENT
    )