from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from pathlib import Path
from datetime import datetime

import gspread
from google.oauth2.service_account import Credentials

from app.core import settings


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

GOOGLE_SHEET_URL = settings.GOOGLE_SHEET_URL
print("GOOGLE_SHEET_URL:", GOOGLE_SHEET_URL)
SERVICE_ACCOUNT_FILE = settings.SERVICE_ACCOUNT_FILE

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

credentials = Credentials.from_service_account_file(
    str(SERVICE_ACCOUNT_FILE),
    scopes=SCOPES,
)

gc = gspread.authorize(credentials)

if not GOOGLE_SHEET_URL:
    raise RuntimeError("GOOGLE_SHEET_URL is not set")

sheet = gc.open_by_url(GOOGLE_SHEET_URL).sheet1 

# Serve /static/*
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/", name="home", include_in_schema=False)
async def home(request: Request):
  return templates.TemplateResponse(
      "index.html",
      {
          "request": request,
          "year": datetime.now().year,
      },
  )


@app.get("/waitlist", include_in_schema=False)
async def waitlist_get(request: Request):
  return templates.TemplateResponse(
      "waitlist.html",
      {
          "request": request,
          "year": datetime.now().year,
      },
  )

@app.post("/waitlist", include_in_schema=False)
async def waitlist_post(
    request: Request,
    first_name: str = Form(...),
    last_name: str = Form(""),
    email: str = Form(...),
    role: str = Form(...),
    notes: str = Form(""),
):
    timestamp = datetime.utcnow().isoformat()

    row = [
        timestamp,
        first_name,
        last_name,
        email,
        role,
        notes,
    ]

    # 2. Append to Google Sheet
    try:
        sheet.append_row(row)
    except Exception as e:
        # For now, print error — later you can log this properly.
        print("Error appending to Google Sheet:", e)

    # 3. Redirect to thank you page
    return RedirectResponse(url="/thank-you", status_code=303)


@app.get("/thank-you", include_in_schema=False)
async def thank_you(request: Request):
  return templates.TemplateResponse(
      "thank_you.html",
      {
          "request": request,
          "year": datetime.now().year,
      },
  )
