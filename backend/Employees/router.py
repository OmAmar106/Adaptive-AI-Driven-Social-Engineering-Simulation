from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.auth.router import get_current_user
from backend.Employees.service import (list_company_employees, get_employee_report, get_company_analytics)
from backend.Employees.schemas import (EmployeeListItem,EmployeeListResponse,EmployeeReportResponse,CompanyAnalyticsResponse,EmployeeVulnerabilityProfileResponse,ColdStartTrainingRequest,ColdStartTrainingResponse)
from backend.Employees.vulnerability_service import (get_employee_vulnerability_profile,)
from backend.Models.cold_start_service import recommend_training, ModelUnavailableError

router = APIRouter(prefix="/employees",tags=["Employees"],)

@router.post(
    "/training-recommendation",
    response_model=ColdStartTrainingResponse,
)
def get_initial_training_recommendation(
    profile: ColdStartTrainingRequest,
    current_user=Depends(get_current_user),
):
    try:
        prediction = recommend_training(profile.model_dump())
    except ModelUnavailableError as exc:
        raise HTTPException(
            status_code=503,
            detail="Training recommendation model is unavailable.",
        ) from exc
    return ColdStartTrainingResponse(
        employee_id=profile.employee_id,
        recommended_initial_training_type=prediction["recommended_initial_training_type"],
        ranking=prediction["ranking"],
        disclaimer=(
            "Synthetic cold-start recommendation based on role exposure; "
            "it is not a measured statement of personal susceptibility."
        ),
    )

@router.get("/", response_model=EmployeeListResponse)
def get_company_employees(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    total, employees = list_company_employees(
        db=db,
        company_user_id=current_user.user_id,
        skip=skip,
        limit=limit,
    )

    return EmployeeListResponse(
        total=total,
        employees=[
            EmployeeListItem(
                employee_id=employee.employee_id,
                name=employee.name,
                email=employee.email,
                total_simulations=employee.total_simulations,
            )
            for employee in employees
        ],
    )

@router.get("/analytics", response_model=CompanyAnalyticsResponse)
def get_company_dashboard_analytics(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return get_company_analytics(
        db=db,
        company_user_id=current_user.user_id,
    )

@router.get("/{employee_id}/report", response_model=EmployeeReportResponse)
def get_employee_individual_report(
    employee_id: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    report = get_employee_report(
        db=db,
        company_user_id=current_user.user_id,
        employee_id=employee_id,
    )
    if report is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found",
        )
    return report

@router.get(
    "/{employee_id}/vulnerability-profile",
    response_model=EmployeeVulnerabilityProfileResponse,
)
def get_employee_vulnerability(
    employee_id: str,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = get_employee_vulnerability_profile(
        db=db,
        company_user_id=current_user.user_id,
        employee_id=employee_id,
    )

    if profile is None:
        raise HTTPException(
            status_code=404,
            detail="Employee not found",
        )

    return profile
