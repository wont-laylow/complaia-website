# Complaia Website

The Complaia marketing website is built with FastAPI and Jinja2. Contact form submissions are appended to a configured Google Sheet.

**Tech stack**: FastAPI, Jinja2 templates, gspread (Google Sheets), uvicorn

**What it does**

- **Contact form**: Presents a form at `/contact` and appends submissions to the first worksheet of the configured Google Sheet.
- **Static site**: Serves CSS and images from `app/static` and HTML templates from `app/templates`.

**Quick Start (Windows / PowerShell)**

- Create a virtual environment and activate it:

  ```powershell
  python -m venv .venv
  .\.venv\Scripts\Activate.ps1
  ```

- Install dependencies:

  ```powershell
  pip install -r requirements.txt
  ```

- Configure environment (see Environment section). The app reads `.env` by default.

- Run the app with uvicorn:

  ```powershell
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
  ```

Open http://localhost:8000 in your browser. The `/assessment` page explains the current readiness review options; the self-service assessment is not live yet.

**Environment / Configuration**

The app uses Pydantic settings and reads `.env` from the repository root. Google Sheets is used by the contact form:

- `GOOGLE_SHEET_URL`: URL of the Google Sheet to append contact submissions to.
- `SERVICE_ACCOUNT_FILE`: Path to a local service account JSON file (optional — defaults to `secrets/service_account.json`).
- `GOOGLE_SERVICE_ACCOUNT_JSON`: JSON string of a Google service account (optional — if provided, the app will use this for production-style deployments).

Examples

- `.env` example (simple, points to local JSON file):

  ```text
  GOOGLE_SHEET_URL=https://docs.google.com/spreadsheets/d/XXXXXXX
  SERVICE_ACCOUNT_FILE=secrets/service_account.json
  ```

- PowerShell ad-hoc environment variable (for one session):

  ```powershell
  $Env:GOOGLE_SHEET_URL = 'https://docs.google.com/spreadsheets/d/XXXXXXX'
  ```

**Google Sheets / Service Account Setup**

- Create a Google Cloud service account and download the service account JSON file.
- Place the JSON at `secrets/service_account.json` or set `SERVICE_ACCOUNT_FILE` to its path.
- Share (or give Editor access to) the target Google Sheet with the service account email (found in the JSON under `client_email`).
- Alternatively, set `GOOGLE_SERVICE_ACCOUNT_JSON` to the entire JSON string if you prefer to inject creds via an environment variable.

**Project Layout**

- `app/main.py`: FastAPI application and route handlers.
- `app/core.py`: Settings (pydantic BaseSettings) and `.env` loading.
- `app/templates/`: Jinja2 page and component templates.
- `app/static/`: CSS and images.
- `secrets/service_account.json`: (not committed) Google service account credentials used to access Sheets.

The first worksheet is used. If it is empty, the app writes a header row before the first submission. Share the spreadsheet with the service account email and grant it edit access.

**Contact form behavior**

- Successful submissions are redirected back to `/contact` with a confirmation message.
- If Google Sheets is not configured or cannot be reached, the form keeps the entered values and displays an error instead of reporting success.

**Design direction**

- The website's design direction was informed by [Unslop](https://github.com/heydamir/unslop), adapted under CC BY.

**Troubleshooting**

- If you see `GOOGLE_SHEET_URL is not set`, confirm `.env` is present and `GOOGLE_SHEET_URL` is set.
- If authorization fails, verify that the service account JSON is valid and that the Google Sheet has been shared with the service account email.
- For local debugging, ensure the path in `SERVICE_ACCOUNT_FILE` is correct and readable by your user.

**Next steps / suggestions**

- Add `README.md` examples for common deployment platforms (Azure, Heroku, AWS Elastic Beanstalk, etc.).
- Add tests (unit tests for form validation, integration tests for Google Sheets mocking).
- Add CI workflow to run linting and tests on push.

**License**

Add a license file if you intend to open-source this repository.
