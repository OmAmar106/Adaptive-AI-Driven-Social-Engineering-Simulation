from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from typing import Literal

class ExecutionLaunchRequest(BaseModel):
    scenario: str = Field(min_length=3, max_length=500)
    persuasion_technique: str = Field(min_length=2, max_length=100)
    audience: str = Field(default="employees", max_length=100)
    dry_run: bool = True
    execution_mode: Literal["ASSESSMENT", "ADAPTIVE"] = "ASSESSMENT"
    channel: Literal["EMAIL", "SMS"] = "EMAIL"

class ExecutionResponse(BaseModel):
    execution_id: str
    request_id: str
    status: str
    channel: str
    total_employees: int
    completed_count: int
    failed_count: int
    rq_job_id: str | None = None
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class EmployeeResultResponse(BaseModel):
    result_id: str
    employee_id: str
    status: str
    email_delivered: bool | None
    email_opened: bool
    link_clicked: bool
    simulated_data_submitted: bool
    reported_phishing: bool
    outcome: str
    persuasion_technique: str | None
    error_message: str | None
    clicked_at: datetime | None
    reported_at: datetime | None
    completed_at: datetime | None
    model_config = ConfigDict(from_attributes=True)

class ExecutionListResponse(BaseModel):
    total: int
    executions: list[ExecutionResponse]