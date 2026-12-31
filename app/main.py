import logging
import re

from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.google_sheets import append_contact_submission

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

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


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
def submit_contact(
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


@app.get("/assessment")
async def assessment(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/assessment.html"
    )
