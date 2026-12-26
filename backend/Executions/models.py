import uuid
import secrets
from datetime import datetime, timezone
from uuid import uuid4
from sqlalchemy import (String,Integer,DateTime,Boolean,ForeignKey,Text,UniqueConstraint,JSON,)
from sqlalchemy.orm import Mapped, mapped_column
from backend.auth.database import Base


def generate_tracking_token() -> str:
    return secrets.token_urlsafe(32)    


class EmailTracking(Base):
    __tablename__ = "email_tracking"

    token: Mapped[str] = mapped_column(
        String(64),
        primary_key=True,
        default=generate_tracking_token,
    )
    result_id: Mapped[str]=mapped_column(
        String,
        ForeignKey("employee_simulation_results.result_id"),
        nullable=False,
        unique=True,
        index=True,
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

    scenario: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    persuasion_technique: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    audience: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    dry_run: Mapped[bool | None] = mapped_column(
        Boolean,
        nullable=True,
    )

    assessment_mode: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    execution_mode: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="LEGACY",
    )

    generated_subject: Mapped[str | None] = mapped_column(
        String(200),
        nullable=True,
    )

    generated_body: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    generated_persuasion_technique: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )
    channel: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="EMAIL",
        server_default="EMAIL",
    )
    channel_selection_reason: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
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

    email_image_loaded_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    email_opened: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    email_replied: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
    )

    replied_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    opened_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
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

    selected_scenario: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    selected_persuasion_technique: Mapped[str | None] = mapped_column(
        String(100),
        nullable=True,
    )

    selection_reason: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    email_template_id: Mapped[str | None] = mapped_column(
        String,
        ForeignKey("simulation_email_templates.template_id"),
        nullable=True,
        index=True,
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

class EmployeeBehaviorEvent(Base):
    __tablename__ = "employee_behavior_events"

    event_id: Mapped[str] = mapped_column(
        String,
        primary_key=True,
        default=lambda: str(uuid.uuid4()),
    )

    result_id: Mapped[str] = mapped_column(
        String,
        ForeignKey("employee_simulation_results.result_id"),
        nullable=False,
        index=True,
    )

    event_type: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
    )

    occurred_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

    event_metadata: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True,
    )

class SimulationEmailTemplate(Base):
    __tablename__ = "simulation_email_templates"

    __table_args__ = (
        UniqueConstraint(
            "execution_id",
            "persuasion_technique",
            name="uq_execution_template_technique",
        ),
    )

    template_id: Mapped[str] = mapped_column(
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

    scenario: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    persuasion_technique: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    subject: Mapped[str] = mapped_column(
        String(200),
        nullable=False,
    )

    body: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
