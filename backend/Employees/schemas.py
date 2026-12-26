from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime
from typing import Literal

class EmployeeListItem(BaseModel):
    employee_id: str
    name: str
    email: str
    total_simulations: int
    model_config = ConfigDict(from_attributes=True)

class EmployeeListResponse(BaseModel):
    total: int
    employees: list[EmployeeListItem]

class EmployeeReportSummary(BaseModel):
    total_simulations: int
    completed: int
    failed: int
    pending: int

class EmployeeBehaviorSummary(BaseModel):
    email_opens: int
    email_replies: int
    link_clicks: int
    phishing_reports: int
    simulated_submissions: int
    training_interactions: int

class SMSMessageItem(BaseModel):
    id: str
    direction: str
    body: str
    status: str
    created_at: datetime

class EmployeeSimulationHistoryItem(BaseModel):
    result_id: str
    execution_id: str
    channel: str
    delivery_status: str
    scenario: str | None
    persuasion_technique: str | None
    status: str
    outcome: str
    email_delivered: bool | None
    email_image_loaded_at: datetime | None = None
    email_opened: bool
    email_replied: bool
    link_clicked: bool
    reported_phishing: bool
    simulated_data_submitted: bool
    selection_reason: str | None
    created_at: datetime
    opened_at: datetime | None
    replied_at: datetime | None
    clicked_at: datetime | None
    reported_at: datetime | None
    completed_at: datetime | None
    sms_messages: list[SMSMessageItem]
    model_config = ConfigDict(from_attributes=True)

class EmployeeReportResponse(BaseModel):
    employee_id: str
    name: str
    email: str
    summary: EmployeeReportSummary
    behavior: EmployeeBehaviorSummary
    history: list[EmployeeSimulationHistoryItem]

class CompanyAnalyticsSummary(BaseModel):
    total_employees: int
    total_simulations: int
    completed: int
    failed: int
    pending: int


class CompanyAnalyticsBehavior(BaseModel):
    email_opens: int
    email_replies: int
    link_clicks: int
    phishing_reports: int
    simulated_submissions: int
    training_interactions: int


class CompanyAnalyticsResponse(BaseModel):
    summary: CompanyAnalyticsSummary
    behavior: CompanyAnalyticsBehavior

class EmployeeVulnerabilityScores(BaseModel):
    urgency_susceptibility: float | None
    authority_susceptibility: float | None
    link_click_susceptibility: float | None
    data_submission_susceptibility: float | None
    reporting_weakness: float | None


class EmployeeVulnerabilityProfileResponse(BaseModel):
    employee_id: str
    name: str
    total_simulations: int
    insufficient_data: bool
    confidence: str
    vulnerabilities: EmployeeVulnerabilityScores
    indicator_intervals: dict[str, dict[str, float | int] | None] = Field(default_factory=dict)


SeniorityLevel = Literal["Individual Contributor", "Manager", "Executive"]
EmploymentType = Literal["Permanent", "Contractor"]
WorkMode = Literal["Office", "Hybrid", "Remote"]
CommunicationLevel = Literal["Low", "Medium", "High"]


class ColdStartTrainingRequest(BaseModel):
    """Company-known employee data available before any simulation."""

    employee_id: str = Field(min_length=1, max_length=100)
    name: str = Field(min_length=1, max_length=150)
    email: str = Field(min_length=3, max_length=254)
    department: str = Field(min_length=1, max_length=100)
    job_role: str = Field(min_length=1, max_length=100)
    location: str = Field(min_length=1, max_length=150)
    preferred_language: str = Field(min_length=2, max_length=10)
    seniority_level: SeniorityLevel
    employment_type: EmploymentType
    work_mode: WorkMode
    handles_payments: bool
    external_communication_level: CommunicationLevel
    privileged_system_access: bool
    age: int = Field(ge=18, le=80)
    description: str = Field(min_length=1, max_length=2000)


class ScamTypeScore(BaseModel):
    scam_type: str
    probability: float = Field(ge=0, le=1)


class ColdStartTrainingResponse(BaseModel):
    employee_id: str
    recommended_initial_training_type: str
    ranking: list[ScamTypeScore]
    model_kind: Literal["synthetic_cold_start"] = "synthetic_cold_start"
    disclaimer: str
