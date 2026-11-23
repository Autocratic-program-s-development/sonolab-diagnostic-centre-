from datetime import datetime
from pydantic import BaseModel, Field
from app.models import StaffRole


class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100)
    password: str = Field(min_length=12, max_length=128)


class StaffResponse(BaseModel):
    id: int
    name: str
    username: str
    role: StaffRole


class ReportResponse(BaseModel):
    id: int
    patient_id: str
    report_number: str
    original_filename: str
    mime_type: str
    created_at: datetime
