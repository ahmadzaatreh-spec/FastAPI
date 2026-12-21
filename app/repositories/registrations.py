from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.registration_request import (
    RegistrationRequest,
    RegistrationStatus,
)


class RegistrationRepository:

    def __init__(self, db: Session):
        self.db = db

    def get_by_id(
        self, request_id: int
    ) -> RegistrationRequest | None:
        return self.db.get(
            RegistrationRequest, request_id
        )

    def get_for_update(
        self, request_id: int
    ) -> RegistrationRequest | None:
        return self.db.scalar(
            select(RegistrationRequest)
            .where(RegistrationRequest.id == request_id)
            .with_for_update()
        )

    def get_pending_by_email(
        self, email: str
    ) -> RegistrationRequest | None:
        return self.db.scalar(
            select(RegistrationRequest).where(
                RegistrationRequest.email == email,
                RegistrationRequest.status
                == RegistrationStatus.PENDING,
            )
        )

    def get_all(
        self,
        status: RegistrationStatus | None = None
    ) -> list[RegistrationRequest]:

        query = select(RegistrationRequest)

        if status is not None:
            query = query.where(
                RegistrationRequest.status == status
            )
        else:
            query = query.where(
                RegistrationRequest.status
                != RegistrationStatus.DELETED
            )

        return list(
            self.db.scalars(query).all()
        )

    def create(
        self, registration: RegistrationRequest
    ) -> RegistrationRequest:

        self.db.add(registration)
        self.db.flush()
        return registration