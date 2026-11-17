from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.auth.database import Base


class TextBeeConversation(Base):
    __tablename__ = "textbee_conversations"

    result_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("employee_simulation_results.result_id"),
        primary_key=True,
    )
    phone: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    device_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    auto_reply: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_inbound_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class TextBeeMessage(Base):
    __tablename__ = "textbee_messages"
    __table_args__ = (
        UniqueConstraint("textbee_sms_id", name="uq_textbee_sms_id"),
        UniqueConstraint("idempotency_key", name="uq_textbee_idempotency_key"),
    )

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    result_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("textbee_conversations.result_id"),
        nullable=False,
        index=True,
    )
    textbee_sms_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    sms_batch_id: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    idempotency_key: Mapped[str | None] = mapped_column(String(100), nullable=True)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    device_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )


class TextBeeWebhookDelivery(Base):
    __tablename__ = "textbee_webhook_deliveries"

    idempotency_key: Mapped[str] = mapped_column(String(100), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
