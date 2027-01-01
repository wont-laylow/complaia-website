"""Google Sheets persistence for local and Cloudflare Worker deployments."""

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlencode

if __package__:
    from .core import settings
else:
    from core import settings

SHEETS_SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
CONTACT_HEADERS = [
    "Submitted at (UTC)",
    "Name",
    "Email",
    "Phone",
    "Organization type",
    "Message",
]


def append_contact_submission(submission: dict[str, str]) -> None:
    """Use gspread for the regular local Uvicorn development server."""
    import gspread
    from google.oauth2.service_account import Credentials

    sheet_url = settings.GOOGLE_SHEET_URL.strip()
    if not sheet_url:
        raise RuntimeError("GOOGLE_SHEET_URL is not configured")

    if settings.GOOGLE_SERVICE_ACCOUNT_JSON:
        credentials = Credentials.from_service_account_info(
            json.loads(settings.GOOGLE_SERVICE_ACCOUNT_JSON),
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

    worksheet = gspread.authorize(credentials).open_by_url(sheet_url).sheet1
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


def _spreadsheet_id(sheet_url: str) -> str:
    match = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]+)", sheet_url)
    if not match:
        raise RuntimeError("GOOGLE_SHEET_URL is not a valid Google Sheets URL")
    return match.group(1)


def _a1_range(sheet_title: str, cells: str) -> str:
    escaped_title = sheet_title.replace("'", "''")
    return quote(f"'{escaped_title}'!{cells}", safe="")


async def _worker_google_request(
    url: str,
    *,
    access_token: str,
    method: str = "GET",
    body: str | None = None,
) -> dict:
    from workers import fetch

    response = await fetch(
        url,
        method=method,
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
        },
        body=body,
    )
    response_text = await response.text()
    if not response.ok:
        raise RuntimeError(
            f"Google API request failed with status {response.status}: "
            f"{response_text[:500]}"
        )
    return json.loads(response_text) if response_text else {}


async def _worker_access_token(service_account_json: str) -> str:
    import google.auth.crypt
    import google.auth.jwt
    from workers import fetch

    service_account_info = json.loads(service_account_json)
    client_email = service_account_info.get("client_email")
    if not client_email or not service_account_info.get("private_key"):
        raise RuntimeError("Google service account JSON is incomplete")

    issued_at = int(datetime.now(timezone.utc).timestamp())
    signer = google.auth.crypt.RSASigner.from_service_account_info(
        service_account_info
    )
    assertion = google.auth.jwt.encode(
        signer,
        {
            "iss": client_email,
            "scope": " ".join(SHEETS_SCOPES),
            "aud": "https://oauth2.googleapis.com/token",
            "iat": issued_at,
            "exp": issued_at + 3600,
        },
    )
    if isinstance(assertion, bytes):
        assertion = assertion.decode("ascii")

    token_response = await fetch(
        "https://oauth2.googleapis.com/token",
        method="POST",
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        body=urlencode(
            {
                "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
                "assertion": assertion,
            }
        ),
    )
    response_text = await token_response.text()
    if not token_response.ok:
        raise RuntimeError(
            "Google OAuth token request failed with status "
            f"{token_response.status}: {response_text[:500]}"
        )
    token_data = json.loads(response_text)
    access_token = token_data.get("access_token")
    if not access_token:
        raise RuntimeError("Google OAuth response did not include an access token")
    return access_token


async def append_contact_submission_worker(
    submission: dict[str, str],
    *,
    sheet_url: str,
    service_account_json: str | None,
) -> None:
    """Append a submission using Workers fetch and Google Sheets REST APIs."""
    if not sheet_url.strip():
        raise RuntimeError("GOOGLE_SHEET_URL is not configured")
    if not service_account_json:
        raise RuntimeError("Google Sheets service account credentials are missing")

    spreadsheet_id = _spreadsheet_id(sheet_url)
    access_token = await _worker_access_token(service_account_json)
    api_root = "https://sheets.googleapis.com/v4/spreadsheets"
    spreadsheet = await _worker_google_request(
        f"{api_root}/{quote(spreadsheet_id, safe='')}?fields=sheets.properties.title",
        access_token=access_token,
    )
    sheets = spreadsheet.get("sheets", [])
    if not sheets:
        raise RuntimeError("The Google spreadsheet does not contain a worksheet")
    sheet_title = sheets[0].get("properties", {}).get("title")
    if not sheet_title:
        raise RuntimeError("Could not determine the first worksheet name")

    header_range = _a1_range(sheet_title, "A1:F1")
    header_data = await _worker_google_request(
        f"{api_root}/{quote(spreadsheet_id, safe='')}/values/{header_range}",
        access_token=access_token,
    )
    if not header_data.get("values"):
        rows = [CONTACT_HEADERS]
    else:
        rows = []

    rows.append(
        [
            datetime.now(timezone.utc).isoformat(timespec="seconds"),
            submission["name"],
            submission["email"],
            submission["phone"],
            submission["organization_type"],
            submission["message"],
        ]
    )
    append_range = _a1_range(sheet_title, "A:F")
    await _worker_google_request(
        f"{api_root}/{quote(spreadsheet_id, safe='')}/values/{append_range}:append"
        "?valueInputOption=RAW&insertDataOption=INSERT_ROWS",
        access_token=access_token,
        method="POST",
        body=json.dumps({"values": rows}),
    )
