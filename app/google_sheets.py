"""Google Sheets persistence for public website forms."""

import json
from datetime import datetime, timezone
from pathlib import Path

import gspread
from google.oauth2.service_account import Credentials

from app.core import settings

SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CONTACT_HEADERS = [
    "Submitted at (UTC)",
    "Name",
    "Email",
    "Phone",
    "Organization type",
    "Message",
]


def _google_sheets_client():
    if settings.GOOGLE_SERVICE_ACCOUNT_JSON:
        service_account_info = json.loads(settings.GOOGLE_SERVICE_ACCOUNT_JSON)
        credentials = Credentials.from_service_account_info(
            service_account_info,
            scopes=SHEETS_SCOPES,
        )
    else:
        credentials_path = Path(settings.SERVICE_ACCOUNT_FILE).expanduser()
        if not credentials_path.is_file():
            raise RuntimeError("Google Sheets service account credentials are missing")
        credentials = Credentials.from_service_account_file(
            str(credentials_path),
            scopes=SHEETS_SCOPES,
        )

    return gspread.authorize(credentials)


def append_contact_submission(submission: dict[str, str]) -> None:
    sheet_url = settings.GOOGLE_SHEET_URL.strip()
    if not sheet_url:
        raise RuntimeError("GOOGLE_SHEET_URL is not configured")

    worksheet = _google_sheets_client().open_by_url(sheet_url).sheet1
    if not worksheet.row_values(1):
        worksheet.append_row(CONTACT_HEADERS, value_input_option="RAW")

    worksheet.append_row(
        [
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            submission["name"],
            submission["email"],
            submission["phone"],
            submission["organization_type"],
            submission["message"],
        ],
        value_input_option="RAW",
    )
