from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse, JSONResponse
from pathlib import Path
from datetime import datetime
import json
import logging

import gspread
from google.oauth2.service_account import Credentials

from app.core import settings

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)

logger = logging.getLogger(__name__)


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

GOOGLE_SHEET_URL = settings.GOOGLE_SHEET_URL
SERVICE_ACCOUNT_FILE = settings.SERVICE_ACCOUNT_FILE

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

if settings.GOOGLE_SERVICE_ACCOUNT_JSON:
    # production
    logger.info("Using production Google Service Account credentials")
    service_account_info = json.loads(settings.GOOGLE_SERVICE_ACCOUNT_JSON)
    credentials = Credentials.from_service_account_info(
       service_account_info, 
       scopes=SCOPES
       )
else:
    # local dev
    logger.info(f"Using local dev credentials from {SERVICE_ACCOUNT_FILE}")
    credentials = Credentials.from_service_account_file(
        str(SERVICE_ACCOUNT_FILE),
        scopes=SCOPES,
    )

logger.info("Authorizing Google Sheets client")
gc = gspread.authorize(credentials)

if not GOOGLE_SHEET_URL:
    logger.error("GOOGLE_SHEET_URL is not set")
    raise RuntimeError("GOOGLE_SHEET_URL is not set")

logger.info(f"Connecting to Google Sheet: {GOOGLE_SHEET_URL}")
sheet = gc.open_by_url(GOOGLE_SHEET_URL).sheet1
logger.info("Successfully connected to Google Sheet") 

# Serve /static/*
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static",
)

templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# heathcheck route
@app.get("/health", include_in_schema=False)
async def health():
    """
    Health check endpoint.  
    """
    logger.debug("Health check requested")
    return JSONResponse(
        {
            "status": "ok",
            "service": "osagyefo-esq",
            "time": datetime.utcnow().isoformat() + "Z",
        }
    )


@app.get("/", name="home", include_in_schema=False)
async def home(request: Request):
    logger.info(f"Home page accessed from {request.client.host if request.client else 'unknown'}")
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "year": datetime.now().year,
        },
    )


@app.get("/waitlist", include_in_schema=False)
async def waitlist_get(request: Request):
    logger.info(f"Waitlist form accessed from {request.client.host if request.client else 'unknown'}")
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
    client_ip = request.client.host if request.client else "unknown"
    
    logger.info(
        f"Waitlist submission received from {client_ip}: "
        f"email={email}, role={role}, first_name={first_name}"
    )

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
        logger.info(f"Successfully added waitlist entry to Google Sheet for email: {email}")
    except Exception as e:
        logger.error(
            f"Error appending to Google Sheet for email {email}: {str(e)}",
            exc_info=True
        )

    # 3. Redirect to thank you page
    return RedirectResponse(url="/thank-you", status_code=303)


@app.get("/thank-you", include_in_schema=False)
async def thank_you(request: Request):
    logger.info(f"Thank you page accessed from {request.client.host if request.client else 'unknown'}")
    return templates.TemplateResponse(
        "thank_you.html",
        {
            "request": request,
            "year": datetime.now().year,
        },
    )
