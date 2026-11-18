from datetime import datetime,timezone
from uuid import uuid4
from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column
from backend.auth.database import Base


class SimulationRequest(Base):
    __tablename__="simulation_requests"
    __table_args__=(
        CheckConstraint(
            "status IN ('PENDING', 'APPROVED', 'REJECTED', 'NEEDS_REVISION')",
            name="ck_simulation_request_status",
        ),
    )
    request_id:Mapped[str]=mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    requested_by:Mapped[str]=mapped_column(String, ForeignKey("users.user_id"), nullable=False, index=True)
    company_name:Mapped[str]=mapped_column(String(150),nullable=False)
    title:Mapped[str]=mapped_column(String(200),nullable=False)
    objective:Mapped[str]=mapped_column(Text,nullable=False)
    employee_count:Mapped[int]=mapped_column(Integer,nullable=False)
    original_filename:Mapped[str]=mapped_column(String(255),nullable=False)
    authorization_confirmed:Mapped[bool]=mapped_column(Boolean,nullable=False)
    status:Mapped[str]=mapped_column(String(30), nullable=False, default="PENDING")
    created_at:Mapped[datetime]=mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )

class RequestEmployee(Base):
    __tablename__="request_employees"
    __table_args__=(
        UniqueConstraint("request_id","employee_id",name="uq_request_employee_id"),
        UniqueConstraint("request_id","email",name="uq_request_employee_email"),
    )
    id:Mapped[str]=mapped_column(String,primary_key=True,default=lambda:str(uuid4()))
    request_id:Mapped[str]=mapped_column(
        String,
        ForeignKey("simulation_requests.request_id",ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    company_employee_id:Mapped[str|None]=mapped_column(
        String,
        ForeignKey("company_employees.employee_id"),
        nullable=True,
        index=True,
    )
    employee_id:Mapped[str]=mapped_column(String(100),nullable=False)
    name:Mapped[str]=mapped_column(String(150),nullable=False)
    email:Mapped[str]=mapped_column(String(254),nullable=False)
    phone:Mapped[str|None]=mapped_column(String(30),nullable=True)
    department:Mapped[str]=mapped_column(String(100),nullable=False)
    job_role:Mapped[str]=mapped_column(String(100),nullable=False)
    location:Mapped[str|None]=mapped_column(String(150),nullable=True)
    preferred_language:Mapped[str|None]=mapped_column(String(50),nullable=True)
    description:Mapped[str|None]=mapped_column(Text,nullable=True)
