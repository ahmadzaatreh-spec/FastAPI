from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.user import User, Role
from app.models.registration_request import (
    RegistrationRequest,
    RegistrationStatus,
)
from app.repositories.users import UserRepository
from app.repositories.registrations import RegistrationRepository


class RegistrationService:

    def __init__(self, db: Session):
        self.db = db
        self.users = UserRepository(db)
        self.registrations = RegistrationRepository(db)

    def get_all(
        self,
        status: RegistrationStatus | None = None
    ) -> list[RegistrationRequest]:

        return self.registrations.get_all(status)

    def get_by_id(
        self, request_id: int
    ) -> RegistrationRequest:

        registration = self.registrations.get_by_id(request_id)

        if registration is None:
            raise HTTPException(
                status_code=404,
                detail="Registration request not found"
            )

        return registration

    def _get_pending(
        self, request_id: int
    ) -> RegistrationRequest:

        registration = self.registrations.get_for_update(
            request_id
        )

        if registration is None:
            raise HTTPException(
                status_code=404,
                detail="Registration request not found"
            )

        if registration.status != RegistrationStatus.PENDING:
            raise HTTPException(
                status_code=409,
                detail="Registration request is not pending"
            )

        return registration

    def confirm(
        self, request_id: int, admin_id: int
    ) -> RegistrationRequest:

        registration = self._get_pending(request_id)

        if self.users.get_by_email(registration.email):
            raise HTTPException(
                status_code=409,
                detail="Email already registered"
            )

        if not registration.password_hash:
            raise HTTPException(
                status_code=409,
                detail="Registration has no valid password"
            )

        user = User(
            name=registration.name,
            email=registration.email,
            password_hash=registration.password_hash,
            role=Role.USER,
            is_active=True
        )

        try:
            self.users.create(user)

            registration.status = RegistrationStatus.CONFIRMED
            registration.reviewed_at = datetime.now(timezone.utc)
            registration.reviewed_by = admin_id
            registration.password_hash = None

            self.db.commit()
            self.db.refresh(registration)

        except IntegrityError:
            self.db.rollback()

            raise HTTPException(
                status_code=409,
                detail="Registration conflicts with existing data"
            )

        return registration

    def reject(
        self,
        request_id: int,
        admin_id: int,
        reason: str | None = None
    ) -> RegistrationRequest:

        registration = self._get_pending(request_id)

        registration.status = RegistrationStatus.REJECTED
        registration.reviewed_at = datetime.now(timezone.utc)
        registration.reviewed_by = admin_id
        registration.rejection_reason = reason
        registration.password_hash = None

        self.db.commit()
        self.db.refresh(registration)

        return registration

    def delete(
        self, request_id: int, admin_id: int
    ) -> None:

        registration = self.registrations.get_for_update(
            request_id
        )

        if registration is None:
            raise HTTPException(
                status_code=404,
                detail="Registration request not found"
            )

        if registration.status == RegistrationStatus.DELETED:
            return

        if registration.status == RegistrationStatus.PENDING:
            registration.reviewed_at = datetime.now(timezone.utc)
            registration.reviewed_by = admin_id

        registration.status = RegistrationStatus.DELETED
        registration.password_hash = None

        self.db.commit()