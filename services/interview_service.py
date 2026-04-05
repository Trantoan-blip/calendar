from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from config import MIN_INTERVIEW_DURATION_MINUTES
from models import InterviewSchedule
from services.google_calendar_service import GoogleCalendarService


# class InterviewService:
#     def __init__(self, db: Session):
#         self.db = db
#         self.calendar_service = GoogleCalendarService()
class InterviewService:
    def __init__(self, db: Session):
        self.db = db
        self.calendar_service = None

    def _get_calendar_service(self):
        if self.calendar_service is None:
            self.calendar_service = GoogleCalendarService()
        return self.calendar_service

    def _now(self):
        return datetime.now()

    def _validate_times(self, start_time: datetime, end_time: datetime):
        if start_time >= end_time:
            raise ValueError("Thời gian bắt đầu phải nhỏ hơn thời gian kết thúc")

        if start_time < self._now():
            raise ValueError("Không được tạo hoặc cập nhật lịch trong quá khứ")

        duration = end_time - start_time
        if duration < timedelta(minutes=MIN_INTERVIEW_DURATION_MINUTES):
            raise ValueError(
                f"Thời lượng phỏng vấn phải tối thiểu {MIN_INTERVIEW_DURATION_MINUTES} phút"
            )

    def _check_interviewer_conflict(
        self,
        interviewer_email: str,
        start_time: datetime,
        end_time: datetime,
        exclude_id=None
    ):
        query = self.db.query(InterviewSchedule).filter(
            InterviewSchedule.interviewer_email == interviewer_email,
            InterviewSchedule.status != "CANCELLED",
            InterviewSchedule.start_time < end_time,
            InterviewSchedule.end_time > start_time
        )

        if exclude_id is not None:
            query = query.filter(InterviewSchedule.id != exclude_id)

        existing = query.first()
        if existing:
            raise ValueError(
                f"Interviewer đã có lịch trùng thời gian với lịch ID={existing.id}"
            )

    def _apply_google_sync_success(self, interview: InterviewSchedule, event_data: dict):
        interview.google_event_id = event_data.get("id")
        interview.google_calendar_link = event_data.get("htmlLink")
        interview.google_meet_link = (
            event_data.get("hangoutLink")
            or event_data.get("conferenceData", {})
            .get("entryPoints", [{}])[0]
            .get("uri")
        )
        interview.sync_status = "SUCCESS"
        interview.last_sync_error = None
        interview.updated_at = self._now()

    def _apply_google_sync_fail(self, interview: InterviewSchedule, error: Exception, fail_status: str):
        interview.sync_status = fail_status
        interview.last_sync_error = str(error)
        interview.updated_at = self._now()

    def get_all(self):
        return self.db.query(InterviewSchedule).order_by(InterviewSchedule.id.desc()).all()

    def get_by_id(self, interview_id: int):
        interview = self.db.query(InterviewSchedule).filter(
            InterviewSchedule.id == interview_id
        ).first()
        if not interview:
            raise ValueError("Không tìm thấy lịch phỏng vấn")
        return interview

    def create_interview(self, payload):
        self._validate_times(payload.start_time, payload.end_time)
        self._check_interviewer_conflict(
            payload.interviewer_email,
            payload.start_time,
            payload.end_time
        )

        now = self._now()
        interview = InterviewSchedule(
            candidate_name=payload.candidate_name,
            candidate_email=payload.candidate_email,
            job_title=payload.job_title,
            interviewer_name=payload.interviewer_name,
            interviewer_email=payload.interviewer_email,
            hr_name=payload.hr_name,
            hr_email=payload.hr_email,
            start_time=payload.start_time,
            end_time=payload.end_time,
            mode=payload.mode,
            location=payload.location,
            note=payload.note,
            status="CREATED",
            sync_status="PENDING_SYNC",
            created_at=now,
            updated_at=now,
        )

        self.db.add(interview)
        self.db.commit()
        self.db.refresh(interview)

        try:
            event = self._get_calendar_service().create_event(interview)
            self._apply_google_sync_success(interview, event)
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Tạo lịch phỏng vấn và đồng bộ Google Calendar thành công"
        except Exception as e:
            self._apply_google_sync_fail(interview, e, "FAILED")
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Lịch đã tạo trong hệ thống nhưng đồng bộ Google Calendar thất bại"

    def update_interview(self, interview_id: int, payload):
        interview = self.get_by_id(interview_id)

        update_data = payload.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(interview, field, value)

        self._validate_times(interview.start_time, interview.end_time)
        self._check_interviewer_conflict(
            interview.interviewer_email,
            interview.start_time,
            interview.end_time,
            exclude_id=interview.id
        )

        interview.status = "RESCHEDULED"
        interview.updated_at = self._now()
        self.db.commit()
        self.db.refresh(interview)

        try:
            if interview.google_event_id:
                event = self._get_calendar_service().update_event(interview)
            else:
                event = self._get_calendar_service().create_event(interview)

            self._apply_google_sync_success(interview, event)
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Cập nhật lịch phỏng vấn và đồng bộ Google Calendar thành công"
        except Exception as e:
            self._apply_google_sync_fail(interview, e, "UPDATE_FAILED")
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Đã cập nhật lịch nội bộ nhưng cập nhật Google Calendar thất bại"

    def cancel_interview(self, interview_id: int):
        interview = self.get_by_id(interview_id)

        interview.status = "CANCELLED"
        interview.updated_at = self._now()
        self.db.commit()
        self.db.refresh(interview)

        try:
            if interview.google_event_id:
                self._get_calendar_service().delete_event(interview.google_event_id)

            interview.sync_status = "CANCELLED"
            interview.last_sync_error = None
            interview.updated_at = self._now()
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Hủy lịch phỏng vấn thành công"
        except Exception as e:
            self._apply_google_sync_fail(interview, e, "CANCEL_SYNC_FAILED")
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Đã hủy lịch nội bộ nhưng hủy trên Google Calendar thất bại"

    def retry_sync(self, interview_id: int):
        interview = self.get_by_id(interview_id)

        if interview.status == "CANCELLED":
            raise ValueError("Không thể đồng bộ lại lịch đã bị hủy")

        try:
            if interview.google_event_id:
                event = self._get_calendar_service().update_event(interview)
            else:
                event = self._get_calendar_service().create_event(interview)

            self._apply_google_sync_success(interview, event)
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Đồng bộ lại Google Calendar thành công"
        except Exception as e:
            self._apply_google_sync_fail(interview, e, "FAILED")
            self.db.commit()
            self.db.refresh(interview)
            return interview, "Đồng bộ lại Google Calendar thất bại"