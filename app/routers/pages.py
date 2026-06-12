from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

from app.dependencies import build_context, templates


router = APIRouter(tags=["Pages"])


@router.get("/", response_class=HTMLResponse, status_code=200, name="home")
async def home_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=build_context(request, page_title="Головна"),
    )
