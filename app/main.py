from fastapi import FastAPI, Request, Form
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from pathlib import Path
from datetime import datetime

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI()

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
  # TODO: save to Google Sheet / database / email service
  # For now, just log to the console so it doesn't break
  print("New waitlist signup:", {
        "first_name": first_name,
        "last_name": last_name,
        "email": email,
        "role": role,
        "notes": notes
    })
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
