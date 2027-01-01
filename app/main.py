import logging
import re
from pathlib import Path

from fastapi import FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

if __package__:
    from .core import request_setting
    from .google_sheets import (
        append_contact_submission,
        append_contact_submission_worker,
    )
else:
    from core import request_setting
    from google_sheets import (
        append_contact_submission,
        append_contact_submission_worker,
    )

app = FastAPI()
logger = logging.getLogger(__name__)

CONTACT_FORM_DEFAULTS = {
    "name": "",
    "email": "",
    "phone": "",
    "organization_type": "",
    "message": "",
}
CONTACT_ORGANIZATION_TYPES = {
    "schools-universities": "Schools and universities",
    "businesses": "Businesses",
    "ngos-nonprofits": "NGOs and non profits",
}
CONTACT_EMAIL_PATTERN = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")

STATIC_DIRECTORY = Path(__file__).parent / "static"
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def contact_template_response(
    request: Request,
    *,
    form_data: dict[str, str] | None = None,
    submitted: bool = False,
    error: str | None = None,
    status_code: int = 200,
):
    context = {
        "submitted": submitted,
        "error": error,
        "form_data": {**CONTACT_FORM_DEFAULTS, **(form_data or {})},
    }
    return templates.TemplateResponse(
        request=request,
        name="pages/contact.html",
        context=context,
        status_code=status_code,
    )


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/home.html"
    )


@app.get("/static/{path:path}", name="static")
async def static_asset(path: str, request: Request):
    worker_env = request.scope.get("env")
    if worker_env is not None:
        response = await worker_env.ASSETS.fetch(f"https://assets.local/{path}")
        body = await response.bytes()
        return Response(
            content=body,
            status_code=response.status,
            headers=response.headers,
        )

    static_root = STATIC_DIRECTORY.resolve()
    asset_path = (static_root / path).resolve()
    if not asset_path.is_relative_to(static_root) or not asset_path.is_file():
        raise HTTPException(status_code=404)
    return FileResponse(asset_path)


@app.get("/services")
async def services(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/services.html"
    )


@app.get("/products")
async def products(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/products.html"
    )


@app.get("/academy")
async def academy(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/academy.html"
    )


@app.get("/resources")
async def resources():
    return RedirectResponse(url="/academy", status_code=301)


@app.get("/about")
async def about(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/about.html"
    )


@app.get("/contact")
async def contact(request: Request, submitted: bool = False):
    return contact_template_response(request, submitted=submitted)


@app.post("/contact", name="submit_contact")
async def submit_contact(
    request: Request,
    name: str = Form(default=""),
    email: str = Form(default=""),
    phone: str = Form(default=""),
    organization_type: str = Form(default=""),
    message: str = Form(default=""),
):
    form_data = {
        "name": name.strip(),
        "email": email.strip(),
        "phone": phone.strip(),
        "organization_type": organization_type.strip(),
        "message": message.strip(),
    }

    error = None
    if not form_data["name"]:
        error = "Please enter your name."
    elif len(form_data["name"]) > 120:
        error = "Please keep your name under 120 characters."
    elif not CONTACT_EMAIL_PATTERN.fullmatch(form_data["email"]):
        error = "Please enter a valid email address."
    elif len(form_data["email"]) > 320:
        error = "Please keep your email address under 320 characters."
    elif len(form_data["phone"]) > 80:
        error = "Please keep your phone number under 80 characters."
    elif form_data["organization_type"] not in CONTACT_ORGANIZATION_TYPES:
        error = "Please select your organization type."
    elif not form_data["message"]:
        error = "Please tell us a little about your AI needs."
    elif len(form_data["message"]) > 5000:
        error = "Please keep your message under 5,000 characters."

    if error:
        return contact_template_response(
            request,
            form_data=form_data,
            error=error,
            status_code=422,
        )

    submission = {
        **form_data,
        "organization_type": CONTACT_ORGANIZATION_TYPES[
            form_data["organization_type"]
        ],
    }
    try:
        worker_env = request.scope.get("env")
        if worker_env is not None:
            await append_contact_submission_worker(
                submission,
                sheet_url=request_setting(request, "GOOGLE_SHEET_URL"),
                service_account_json=request_setting(
                    request,
                    "GOOGLE_SERVICE_ACCOUNT_JSON",
                ),
            )
        else:
            append_contact_submission(submission)
    except Exception:
        logger.exception("Could not save a contact inquiry to Google Sheets")
        return contact_template_response(
            request,
            form_data=form_data,
            error="We couldn't send your message right now. Please try again shortly.",
            status_code=503,
        )

    return RedirectResponse(
        url=f"{request.url_for('contact')}?submitted=true",
        status_code=303,
    )


@app.get("/assessment", include_in_schema=False)
async def assessment():
    return RedirectResponse(url="/contact", status_code=301)
