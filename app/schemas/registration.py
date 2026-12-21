from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from app.models.registration_request import RegistrationStatus


class RegistrationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: EmailStr
    status: RegistrationStatus
    created_at: datetime
    reviewed_at: datetime | None
    reviewed_by: int | None
    rejection_reason: str | None


class RegistrationReject(BaseModel):
    reason: str | None = Field(
        default=None,
        max_length=255
    )