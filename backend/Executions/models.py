import secrets
import string
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import (String,Integer,DateTime,Boolean,ForeignKey,Text,UniqueConstraint,)
from sqlalchemy.orm import Mapped, mapped_column
from backend.auth.database import Base


def generate_tracking_token() -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(10))


class EmailTracking(Base):
    __tablename__ = "email_tracking"

    email: Mapped[str] = mapped_column(String(254), primary_key=True)
    token: Mapped[str] = mapped_column(
        String(10),
        nullable=False,
        unique=True,
        default=generate_tracking_token,
    )
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

class SimulationExecution(Base):
    __tablename__ = "simulation_executions"

    execution_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    request_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("simulation_requests.request_id"),
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="QUEUED",
    )

    total_employees: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    completed_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    failed_count: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    rq_job_id: Mapped[str | None] = mapped_column(
    String(100),
    nullable=True,
    unique=True,
    )


class EmployeeSimulationResult(Base):
    __tablename__ = "employee_simulation_results"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "employee_id",
            name="uq_execution_employee",
        ),
    )

    result_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    execution_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("simulation_executions.execution_id"),
        nullable=False,
        index=True,
    )

    employee_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("request_employees.id"),
        nullable=False,
        index=True,
    )

    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="QUEUED",
    )

    email_delivered: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    email_opened: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    link_clicked: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    simulated_data_submitted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    reported_phishing: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    outcome: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="PENDING",
    )

    persuasion_technique: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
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

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )