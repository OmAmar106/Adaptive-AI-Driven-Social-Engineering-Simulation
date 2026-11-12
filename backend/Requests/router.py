from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.auth.router import get_current_user
from backend.Requests.models import SimulationRequest, RequestEmployee
from backend.Requests.schema import SimulationRequestResponse
from backend.Utils.csv_validator import validate_employee_csv
from backend.Employees.models import CompanyEmployee

router = APIRouter(prefix="/requests", tags=["Simulation Requests"])
@router.post(
    "/",
    response_model=SimulationRequestResponse,
    status_code=201,
)

async def create_simulation_request(
    company_name:str=Form(...,min_length=2,max_length=150),
    title:str=Form(...,min_length=3,max_length=200),
    objective:str=Form(...,min_length=10,max_length=2000),
    authorization_confirmed:bool=Form(...),
    file: UploadFile=File(...),
    current_user=Depends(get_current_user),
    db: Session=Depends(get_db),
):
    if current_user.user_type!="user":
        raise HTTPException(
            status_code=403,
            detail="Only company users can submit simulation requests.",
        )

    if not authorization_confirmed:
        raise HTTPException(
            status_code=400,
            detail="You must confirm authorization to submit employee data.",
        )

    employees=await validate_employee_csv(file)

    request=SimulationRequest(
        requested_by=current_user.user_id,
        company_name=company_name.strip(),
        title=title.strip(),
        objective=objective.strip(),
        employee_count=len(employees),
        original_filename=file.filename,
        authorization_confirmed=True,
        status="PENDING",
    )

    try:
        db.add(request)
        db.flush()

        employee_records=[]

        for employee in employees:
            company_employee = (
                db.query(CompanyEmployee)
                .filter(
                    CompanyEmployee.company_user_id == current_user.user_id,
                    CompanyEmployee.normalized_email == employee["email"],
                )
                .first()
            )
            if company_employee is None:
                company_employee = CompanyEmployee(
                    company_user_id=current_user.user_id,
                    name=employee["name"],
                    normalized_email=employee["email"],
                )
                db.add(company_employee)
                db.flush()
            else:
                company_employee.name=employee["name"]

            employee_record = RequestEmployee(
                request_id=request.request_id,
                company_employee_id=company_employee.employee_id,
                **employee,
            )

            employee_records.append(employee_record)

        db.add_all(employee_records)

        db.commit()
        db.refresh(request)
        return request

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not save the simulation request.",
        )
    finally:
        await file.close()

@router.get(
    "/my",
    response_model=list[SimulationRequestResponse],
)
def get_my_simulation_requests(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if current_user.user_type != "user":
        raise HTTPException(
            status_code=403,
            detail="Only company users can view their simulation requests.",
        )

    requests = (
        db.query(SimulationRequest)
        .filter(SimulationRequest.requested_by == current_user.user_id)
        .order_by(SimulationRequest.created_at.desc())
        .all()
    )

    return requests