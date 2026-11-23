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
    active: bool
    must_change_password: bool


class CreateStaffRequest(BaseModel):
    username: str = Field(min_length=3, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    name: str = Field(min_length=2, max_length=100)
    role: StaffRole
    password: str = Field(min_length=12, max_length=128)


class UpdateStaffRequest(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    role: StaffRole | None = None
    active: bool | None = None


class StaffListResponse(BaseModel):
    users: list[StaffResponse]


class ReportResponse(BaseModel):
    id: int
    patient_id: str
    report_number: str
    original_filename: str
    mime_type: str
    created_at: datetime
