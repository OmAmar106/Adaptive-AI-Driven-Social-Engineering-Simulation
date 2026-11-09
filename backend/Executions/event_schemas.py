from datetime import datetime
from pydantic import BaseModel, ConfigDict

class BehaviorEventResponse(BaseModel):
    event_id: str
    result_id: str
    event_type: str
    occurred_at: datetime
    event_metadata: dict | None = None
    model_config = ConfigDict(from_attributes=True)