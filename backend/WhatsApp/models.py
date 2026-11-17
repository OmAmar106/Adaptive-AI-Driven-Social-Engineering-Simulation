from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, ForeignKey, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from backend.auth.database import Base


class WhatsAppConversation(Base):
    __tablename__ = "whatsapp_conversations"
    result_id: Mapped[str] = mapped_column(String, ForeignKey("employee_simulation_results.result_id"), primary_key=True)
    phone: Mapped[str] = mapped_column(String(30), nullable=False, index=True)
    auto_reply: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    last_inbound_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class WhatsAppMessage(Base):
    __tablename__ = "whatsapp_messages"
    __table_args__ = (UniqueConstraint("meta_message_id", name="uq_whatsapp_meta_message_id"),)
    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    result_id: Mapped[str] = mapped_column(String, ForeignKey("whatsapp_conversations.result_id"), nullable=False, index=True)
    meta_message_id: Mapped[str | None] = mapped_column(String(150), index=True)
    direction: Mapped[str] = mapped_column(String(10), nullable=False)
    body: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(30), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
