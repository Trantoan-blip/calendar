from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build

from config import (
    DEFAULT_TIMEZONE,
    GOOGLE_CALENDAR_ID,
    GOOGLE_SCOPES,
    GOOGLE_SERVICE_ACCOUNT_FILE,
)


class GoogleCalendarService:
    def __init__(self):
        self.service = self._build_service()

    def _build_service(self):
        credentials = Credentials.from_service_account_file(
            GOOGLE_SERVICE_ACCOUNT_FILE,
            scopes=GOOGLE_SCOPES
        )
        return build("calendar", "v3", credentials=credentials)

    def build_event_body(self, interview):
        # attendees = [
        #     {"email": interview.hr_email},
        #     {"email": interview.interviewer_email},
        # ]

        # if interview.candidate_email:
        #     attendees.append({"email": interview.candidate_email})

        event = {
            "summary": f"Phỏng vấn - {interview.candidate_name} - {interview.job_title}",
            "location": interview.location or "",
            "description": (
                f"Ứng viên: {interview.candidate_name}\n"
                f"Email ứng viên: {interview.candidate_email or 'Không có'}\n"
                f"Vị trí: {interview.job_title}\n"
                f"HR: {interview.hr_name or ''} - {interview.hr_email}\n"
                f"Interviewer: {interview.interviewer_name or ''} - {interview.interviewer_email}\n"
                f"Hình thức: {interview.mode}\n"
                f"Ghi chú: {interview.note or ''}"
            ),
            "start": {
                "dateTime": interview.start_time.isoformat(),
                "timeZone": DEFAULT_TIMEZONE,
            },
            "end": {
                "dateTime": interview.end_time.isoformat(),
                "timeZone": DEFAULT_TIMEZONE,
            },
        }

        if interview.mode == "ONLINE":
            event["conferenceData"] = {
                "createRequest": {
                    "requestId": f"interview-{interview.id}"
                }
            }

        return event

    def create_event(self, interview):
        body = self.build_event_body(interview)
        return self.service.events().insert(
            calendarId=GOOGLE_CALENDAR_ID,
            body=body,
            sendUpdates="all",
            conferenceDataVersion=1 if interview.mode == "ONLINE" else 0
        ).execute()

    def update_event(self, interview):
        if not interview.google_event_id:
            raise ValueError("Không có google_event_id để cập nhật")

        body = self.build_event_body(interview)
        return self.service.events().update(
            calendarId=GOOGLE_CALENDAR_ID,
            eventId=interview.google_event_id,
            body=body,
            sendUpdates="all",
            conferenceDataVersion=1 if interview.mode == "ONLINE" else 0
        ).execute()

    def delete_event(self, google_event_id: str):
        self.service.events().delete(
            calendarId=GOOGLE_CALENDAR_ID,
            eventId=google_event_id,
            sendUpdates="all"
        ).execute()