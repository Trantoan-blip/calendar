from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_URL = "sqlite:///./recruitment.db"

GOOGLE_SCOPES = ["https://www.googleapis.com/auth/calendar"]
GOOGLE_SERVICE_ACCOUNT_FILE = str(BASE_DIR / "service_account.json")

# Nên dùng email calendar thật đã share quyền cho service account
GOOGLE_CALENDAR_ID = "trantoan278@gmail.com"

DEFAULT_TIMEZONE = "Asia/Ho_Chi_Minh"
MIN_INTERVIEW_DURATION_MINUTES = 15