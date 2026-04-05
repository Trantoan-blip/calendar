from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


class InterviewSchedule(Base):
    __tablename__ = "interview_schedule"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)

    candidate_name: Mapped[str] = mapped_column(String(100), nullable=False)
    candidate_email: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)

    job_title: Mapped[str] = mapped_column(String(150), nullable=False)

    interviewer_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    interviewer_email: Mapped[str] = mapped_column(String(255), nullable=False)

    hr_name: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    hr_email: Mapped[str] = mapped_column(String(255), nullable=False)

    start_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_time: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    mode: Mapped[str] = mapped_column(String(20), nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    status: Mapped[str] = mapped_column(String(50), nullable=False, default="CREATED")
    sync_status: Mapped[str] = mapped_column(String(50), nullable=False, default="PENDING_SYNC")

    google_event_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    google_calendar_link: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    google_meet_link: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)

    last_sync_error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)