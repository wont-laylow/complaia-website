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
  pip install -r requirements-local.txt
  ```

- Configure environment (see Environment section). The app reads `.env` by default.

- Run the app with uvicorn:

  ```powershell
  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
  ```

Open http://localhost:8000 in your browser. The retired `/assessment` URL redirects to `/contact`.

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

**Cloudflare deployment**

This project deploys as a Python Worker with Workers Static Assets. The standard Pages static upload does not run the FastAPI application. `wrangler.jsonc` points to `app/worker_entry.py`, which exposes the FastAPI app through Cloudflare's ASGI adapter. The local-only `requirements-local.txt` is separate from Worker dependencies because Pywrangler reads `pyproject.toml` and rejects a `requirements.txt` in the project root.

Requirements:

- Install Node.js and `uv` on the deployment machine.
- In `wrangler.jsonc`, keep `assets.directory` pointed at `app/static`. The Worker maps those files to the existing `/static/...` URLs.
- Set `GOOGLE_SHEET_URL` as a Worker variable.
- Set `GOOGLE_SERVICE_ACCOUNT_JSON` as a Worker secret. Do not upload `secrets/service_account.json` or put service account JSON in `wrangler.jsonc`.
- Share the target Google Sheet with the service account email and grant it edit access.

Authenticate Wrangler with `uv run pywrangler login`. Set `GOOGLE_SHEET_URL` in the Worker’s Variables and Secrets settings. After creating the Worker, add the JSON credential interactively with `uv run pywrangler secret put GOOGLE_SERVICE_ACCOUNT_JSON` (or add it through the dashboard’s secret field).

For a local Cloudflare Worker preview, create an untracked `.dev.vars` file in the repository root with `GOOGLE_SHEET_URL` and `GOOGLE_SERVICE_ACCOUNT_JSON`. The service account JSON value must be on one line. For local Uvicorn development, the existing `.env` and service-account file configuration continue to work.

From the repository root:

```powershell
uv run pywrangler dev
```

Open the local URL printed by Pywrangler and check the pages and static assets. The contact form needs the Google credentials above to save a submission. After the Worker account is authenticated and production variables/secrets are configured, deploy with:

```powershell
uv run pywrangler deploy
```

The Worker uses Cloudflare's `fetch` API and Google's Sheets REST API for contact submissions. It does not use the local service-account file or `gspread` in the deployed runtime. Pywrangler must be able to resolve and bundle the Python dependencies in `pyproject.toml`; Python package availability on Workers can differ from a normal virtual environment.

**Next steps / suggestions**

- Add `README.md` examples for common deployment platforms (Azure, Heroku, AWS Elastic Beanstalk, etc.).
- Add tests (unit tests for form validation, integration tests for Google Sheets mocking).
- Add CI workflow to run linting and tests on push.

**License**

Add a license file if you intend to open-source this repository.
