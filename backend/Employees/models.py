from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from backend.auth.database import Base

class CompanyEmployee(Base):
    __tablename__ = "company_employees"
    __table_args__ = (
        UniqueConstraint(
            "company_user_id",
            "normalized_email",
            name="uq_company_employee_email",
        ),
    )

    employee_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    company_user_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("users.user_id"),
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    normalized_email: Mapped[str] = mapped_column(
        String(254),
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )