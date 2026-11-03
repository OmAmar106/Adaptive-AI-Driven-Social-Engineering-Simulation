from pydantic import BaseModel,Field

class EmailTextRequest(BaseModel):
    content: str=Field(
        min_length=1,
        max_length=500000,
        description="Raw email content or pasted email body"
    )