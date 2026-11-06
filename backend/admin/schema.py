from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

RequestStatus = Literal[
    "PENDING",
    "APPROVED",
    "REJECTED",
    "NEEDS_REVISION",
]

class AdminRequestResponse(BaseModel):
    request_id: str
    requested_by: str
    company_name: str
    title: str
    objective: str
    employee_count: int
    original_filename: str
    authorization_confirmed: bool
    status: RequestStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EmployeeResponse(BaseModel):
    employee_id: str
    name: str
    email: str
    phone: str | None
    department: str
    job_role: str
    location: str | None
    preferred_language: str | None

    model_config = ConfigDict(from_attributes=True)


class AdminRequestDetailResponse(AdminRequestResponse):
    employees: list[EmployeeResponse]


class ReviewReason(BaseModel):
    reason: str = Field(min_length=5, max_length=1000)