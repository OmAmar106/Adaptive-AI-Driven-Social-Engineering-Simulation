from pydantic import BaseModel, ConfigDict
from datetime import datetime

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
    link_clicks: int
    phishing_reports: int
    simulated_submissions: int
    training_interactions: int

class EmployeeSimulationHistoryItem(BaseModel):
    result_id: str
    execution_id: str
    scenario: str | None
    persuasion_technique: str | None
    status: str
    outcome: str
    email_delivered: bool | None
    email_opened: bool
    link_clicked: bool
    reported_phishing: bool
    simulated_data_submitted: bool
    created_at: datetime
    completed_at: datetime | None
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