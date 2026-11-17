from fastapi import APIRouter, Depends, HTTPException, status

from backend.auth.router import get_current_user
from backend.Detection.schemas import (
    EmailDetectionRequest,
    EmailDetectionResponse,
    EmailModelInfoResponse,
)
from backend.Detection.service import (
    ModelUnavailableError,
    email_detection_service,
)


router = APIRouter(prefix="/detection", tags=["Email Detection"])


@router.post("/email", response_model=EmailDetectionResponse)
def detect_email(
    payload: EmailDetectionRequest,
    _current_user=Depends(get_current_user),
):
    try:
        return email_detection_service.predict(payload.subject, payload.body)
    except ModelUnavailableError as error:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(error),
        ) from error


@router.get("/email/model", response_model=EmailModelInfoResponse)
def get_email_model_info(_current_user=Depends(get_current_user)):
    return email_detection_service.model_info()
