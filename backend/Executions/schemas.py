from datetime import datetime
from pydantic import BaseModel, ConfigDict
from typing import Literal

class ExecutionLaunchRequest(BaseModel):
    channel: Literal["AUTO", "EMAIL", "SMS"] = "AUTO"

class ExecutionResponse(BaseModel):
    execution_id: str
    request_id: str
    status: str
    channel: str
    total_employees: int
    completed_count: int
    failed_count: int
    dry_run: bool | None
    channel_selection_reason: str | None
    rq_job_id: str | None = None
    created_at: datetime
    started_at: datetime | None = None
    completed_at: datetime | None = None
    model_config = ConfigDict(from_attributes=True)


class EmployeeResultResponse(BaseModel):
    result_id: str
    employee_id: str
    employee_name: str
    employee_email: str
    employee_phone: str | None
    dry_run: bool
    delivery_status: str
    status: str
    email_delivered: bool | None
    email_image_loaded_at: datetime | None = None
    email_opened: bool
    email_replied: bool
    link_clicked: bool
    simulated_data_submitted: bool
    reported_phishing: bool
    outcome: str
    persuasion_technique: str | None
    selected_scenario: str | None
    selected_persuasion_technique: str | None
    selection_reason: str | None
    error_message: str | None
    clicked_at: datetime | None
    reported_at: datetime | None
    completed_at: datetime | None
    replied_at: datetime | None
    model_config = ConfigDict(from_attributes=True)

class ExecutionListResponse(BaseModel):
    total: int
    executions: list[ExecutionResponse]
