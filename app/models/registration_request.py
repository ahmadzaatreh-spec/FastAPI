from datetime import datetime
from enum import Enum

from sqlalchemy import DateTime, ForeignKey, Index, String, func, text
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class RegistrationStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    REJECTED = "rejected"
    DELETED = "deleted"


class RegistrationRequest(Base):
    __tablename__ = "registration_requests"
    
    __table_args__ = (
        Index(
            "uq_pending_registration_email",
            "email",
            unique=True,
            postgresql_where=text("status = 'PENDING'")
        ),
    )
    
    id: Mapped[int] = mapped_column(primary_key=True)

    name: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(255), nullable=False, index=True
    )

    password_hash: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )

    status: Mapped[RegistrationStatus] = mapped_column(
        default=RegistrationStatus.PENDING,
        nullable=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    reviewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    reviewed_by: Mapped[int | None] = mapped_column(
        ForeignKey("users.id"), nullable=True
    )

    rejection_reason: Mapped[str | None] = mapped_column(
        String(255), nullable=True
    )