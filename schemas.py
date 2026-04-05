from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, field_validator

VALID_MODES = {"ONLINE", "OFFLINE"}


class InterviewBase(BaseModel):
    candidate_name: str
    candidate_email: Optional[EmailStr] = None
    job_title: str

    interviewer_name: Optional[str] = None
    interviewer_email: EmailStr

    hr_name: Optional[str] = None
    hr_email: EmailStr

    start_time: datetime
    end_time: datetime

    mode: str
    location: Optional[str] = None
    note: Optional[str] = None

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, value: str) -> str:
        value = value.upper().strip()
        if value not in VALID_MODES:
            raise ValueError("mode phải là ONLINE hoặc OFFLINE")
        return value


class InterviewCreate(InterviewBase):
    pass


class InterviewUpdate(BaseModel):
    candidate_name: Optional[str] = None
    candidate_email: Optional[EmailStr] = None
    job_title: Optional[str] = None

    interviewer_name: Optional[str] = None
    interviewer_email: Optional[EmailStr] = None

    hr_name: Optional[str] = None
    hr_email: Optional[EmailStr] = None

    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    mode: Optional[str] = None
    location: Optional[str] = None
    note: Optional[str] = None
    status: Optional[str] = None

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, value):
        if value is None:
            return value
        value = value.upper().strip()
        if value not in VALID_MODES:
            raise ValueError("mode phải là ONLINE hoặc OFFLINE")
        return value


class InterviewResponse(BaseModel):
    id: int
    candidate_name: str
    candidate_email: Optional[str]
    job_title: str
    interviewer_name: Optional[str]
    interviewer_email: str
    hr_name: Optional[str]
    hr_email: str
    start_time: datetime
    end_time: datetime
    mode: str
    location: Optional[str]
    note: Optional[str]
    status: str
    sync_status: str
    google_event_id: Optional[str]
    google_calendar_link: Optional[str]
    google_meet_link: Optional[str]
    last_sync_error: Optional[str]

    class Config:
        from_attributes = True


class InterviewActionResponse(BaseModel):
    message: str
    data: InterviewResponse