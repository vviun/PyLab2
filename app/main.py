from fastapi import FastAPI, Request, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException as StarletteHTTPException
from starlette.middleware.sessions import SessionMiddleware

from app.config import settings
from app.dependencies import add_flash, build_context, templates
from app.routers import admin, auth, pages, user


app = FastAPI(
    title=settings.app_name,
    description=settings.app_description,
    version=settings.app_version,
)

app.add_middleware(
    SessionMiddleware,
    secret_key=settings.secret_key,
    session_cookie="student_visit_card_session",
    same_site="lax",
    https_only=False,
)

app.mount("/static", StaticFiles(directory=str(settings.static_dir)), name="static")

app.include_router(pages.router)
app.include_router(auth.router)
app.include_router(user.router)
app.include_router(admin.router)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(request: Request, exc: StarletteHTTPException):
    if exc.status_code == status.HTTP_401_UNAUTHORIZED:
        add_flash(request, "Спочатку увійдіть у систему.", "warning")
        return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)

    error_title = "Помилка"
    if exc.status_code == status.HTTP_403_FORBIDDEN:
        error_title = "Доступ заборонено"
    elif exc.status_code == status.HTTP_404_NOT_FOUND:
        error_title = "Сторінку не знайдено"

    return templates.TemplateResponse(
        request=request,
        name="error.html",
        context=build_context(
            request,
            page_title=error_title,
            error_title=error_title,
            error_message=exc.detail or "Сталася помилка під час обробки запиту.",
            status_code=exc.status_code,
        ),
        status_code=exc.status_code,
    )
