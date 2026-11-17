from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import (String, Text, DateTime, Boolean, ForeignKey, UniqueConstraint,)
from sqlalchemy.orm import Mapped, mapped_column
from backend.auth.database import Base
class SimulatedSMS(Base):
    __tablename__ = "simulated_sms"
    __table_args__ = (
        UniqueConstraint(
            "result_id",
            name="uq_simulated_sms_result",
        ),
    )
    sms_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    result_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("employee_simulation_results.result_id"),
        nullable=False,
        index=True,
    )
    sender_name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )
    message_body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )
    training_url: Mapped[str | None] = mapped_column(
        String(1000),
        nullable=True,
    )
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="QUEUED",
    )
    delivered_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    viewed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    clicked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    reported_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

class SMSInvitation(Base):
    __tablename__ = "sms_invitations"
    invitation_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )
    result_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("employee_simulation_results.result_id"),
        nullable=False,
        unique=True,
        index=True,
    )
    token_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
        index=True,
    )
    expires_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    consumed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    revoked_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )