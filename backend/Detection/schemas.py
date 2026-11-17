from pydantic import BaseModel, Field, field_validator


class EmailDetectionRequest(BaseModel):
    subject: str = Field(default="", max_length=2_000)
    body: str = Field(max_length=200_000)

    @field_validator("body")
    @classmethod
    def validate_body(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Email body cannot be empty.")
        return value


class EmailDetectionResponse(BaseModel):
    label: str
    confidence: float
    spam_probability: float
    risk_score: int
    indicators: list[str]
    model_version: str
    threshold: float


class EmailModelInfoResponse(BaseModel):
    available: bool
    model_version: str | None = None
    trained_at: str | None = None
    training_rows: int | None = None
    evaluation_rows: int | None = None
    metrics: dict[str, float] | None = None
