from datetime import datetime
from pydantic import BaseModel,ConfigDict

class SimulationRequestResponse(BaseModel):
    request_id:str
    company_name:str
    title:str
    objective:str
    employee_count:int
    status:str
    original_filename:str
    created_at:datetime
    model_config=ConfigDict(from_attributes=True)