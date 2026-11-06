from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
from backend.auth.database import get_db
from backend.auth.router import require_admin
from backend.Requests.models import SimulationRequest, RequestEmployee
from backend.admin.schema import (
    AdminRequestResponse,
    AdminRequestDetailResponse,
    EmployeeResponse,
    ReviewReason,
)

router = APIRouter(prefix="/admin", tags=["Admin"])

def get_request_or_404(request_id: str, db: Session):
    request = db.get(SimulationRequest, request_id)

    if request is None:
        raise HTTPException(
            status_code=404,
            detail="Simulation request not found.",
        )
    return request

def require_pending_request(request: SimulationRequest):
    if request.status != "PENDING":
        raise HTTPException(
            status_code=409,
            detail=f"Cannot review a request with status {request.status}.",
        )

@router.get(
    "/requests",
    response_model=list[AdminRequestResponse],
)
def list_requests(
    status_filter: Literal[
        "PENDING",
        "APPROVED",
        "REJECTED",
        "NEEDS_REVISION",
    ] | None = Query(default=None, alias="status"),
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    statement = select(SimulationRequest)
    if status_filter:
        statement = statement.where(
            SimulationRequest.status == status_filter
        )
    statement = statement.order_by(
        SimulationRequest.created_at.desc()
    )
    return db.scalars(statement).all()

@router.get(
    "/requests/{request_id}",
    response_model=AdminRequestDetailResponse,
)
def get_request_details(
    request_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    request = get_request_or_404(request_id, db)
    employees = db.scalars(
        select(RequestEmployee).where(
            RequestEmployee.request_id == request_id
        )
    ).all()
    return {
        "request_id": request.request_id,
        "requested_by": request.requested_by,
        "company_name": request.company_name,
        "title": request.title,
        "objective": request.objective,
        "employee_count": request.employee_count,
        "original_filename": request.original_filename,
        "authorization_confirmed": request.authorization_confirmed,
        "status": request.status,
        "created_at": request.created_at,
        "employees": employees,
    }

@router.patch(
    "/requests/{request_id}/approve",
    response_model=AdminRequestResponse,
)
def approve_request(
    request_id: str,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    request = get_request_or_404(request_id, db)
    require_pending_request(request)
    request.status = "APPROVED"
    try:
        db.commit()
        db.refresh(request)
        return request
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not approve the simulation request.",
        )

@router.patch(
    "/requests/{request_id}/reject",
    response_model=AdminRequestResponse,
)
def reject_request(
    request_id: str,
    payload: ReviewReason,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    request = get_request_or_404(request_id, db)
    require_pending_request(request)
    request.status = "REJECTED"
    try:
        db.commit()
        db.refresh(request)
        return request
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not reject the simulation request.",
        )

@router.patch(
    "/requests/{request_id}/revision",
    response_model=AdminRequestResponse,
)
def request_revision(
    request_id: str,
    payload: ReviewReason,
    admin=Depends(require_admin),
    db: Session = Depends(get_db),
):
    request = get_request_or_404(request_id, db)
    require_pending_request(request)
    request.status = "NEEDS_REVISION"

    try:
        db.commit()
        db.refresh(request)
        return request
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Could not request revisions.",
        )