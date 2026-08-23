from pydantic import BaseModel

class TrackResponse(BaseModel):
    session_id: str
    status: str
    history_length: int

class HealthResponse(BaseModel):
    status: str
    redis: str
    model_loaded: bool
    version: str

class ErrorResponse(BaseModel):
    detail: str
    error_code: str | None = None
