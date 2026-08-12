from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI()

app.mount(
    "/static",
    StaticFiles(directory="app/static"),
    name="static"
)

templates = Jinja2Templates(directory="app/templates")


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


@app.get("/about")
async def about(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/about.html"
    )


@app.get("/contact")
async def contact(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/contact.html"
    )


@app.get("/assessment")
async def assessment(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="pages/assessment.html"
    )