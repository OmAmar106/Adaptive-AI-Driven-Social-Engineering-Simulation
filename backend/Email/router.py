from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import update
from sqlalchemy.orm import Session

from backend.auth.database import get_db
from backend.Executions.models import EmailTracking

router = APIRouter(tags=["Tracking"])


@router.get("/track/{token}", include_in_schema=False)
def track_email(token: str, db: Session = Depends(get_db)):
    db.execute(
        update(EmailTracking)
        .where(EmailTracking.token == token)
        .values(count=EmailTracking.count + 1)
    )
    db.commit()
    raise HTTPException(status_code=404, detail="Not Found")
