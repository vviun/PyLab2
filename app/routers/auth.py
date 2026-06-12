from typing import Annotated, Any

from fastapi import APIRouter, Depends, Form, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from pydantic import ValidationError

from app.dependencies import (
    add_flash,
    build_context,
    get_auth_service,
    get_current_user,
    templates,
)
from app.models import StudentProfile, StoredUser, UserCreate, UserLogin
from app.services.auth_service import AuthService


router = APIRouter(tags=["Authentication"])


def _register_form_data(
    username: str = "",
    full_name: str = "",
    group: str = "",
    specialty: str = "",
    study_year: str = "",
) -> dict[str, str]:
    return {
        "username": username,
        "full_name": full_name,
        "group": group,
        "specialty": specialty,
        "study_year": study_year,
    }


def _first_validation_error(exc: ValidationError) -> str:
    return str(exc.errors()[0]["msg"])


def _render_auth_template(
    request: Request,
    template_name: str,
    *,
    page_title: str,
    status_code: int = status.HTTP_200_OK,
    **context: Any,
):
    return templates.TemplateResponse(
        request=request,
        name=template_name,
        context=build_context(request, page_title=page_title, **context),
        status_code=status_code,
    )


def _render_register_error(
    request: Request,
    error: str,
    *,
    username: str,
    full_name: str,
    group: str,
    specialty: str,
    study_year: str,
    status_code: int,
):
    return _render_auth_template(
        request,
        "register.html",
        page_title="Реєстрація",
        error=error,
        form_data=_register_form_data(
            username=username,
            full_name=full_name,
            group=group,
            specialty=specialty,
            study_year=study_year,
        ),
        status_code=status_code,
    )


@router.get("/register", response_class=HTMLResponse, status_code=200, name="show_register")
async def show_register_page(
    request: Request,
    current_user: StoredUser | None = Depends(get_current_user),
):
    if current_user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    return _render_auth_template(
        request,
        "register.html",
        page_title="Реєстрація",
        form_data=_register_form_data(),
    )


@router.post("/register", response_class=HTMLResponse, status_code=201, name="register")
async def register_user(
    request: Request,
    username: Annotated[str, Form(...)],
    password: Annotated[str, Form(...)],
    full_name: Annotated[str, Form(...)],
    group: Annotated[str, Form(...)],
    specialty: Annotated[str, Form(...)],
    study_year: Annotated[str, Form(...)],
    service: AuthService = Depends(get_auth_service),
):
    try:
        student_profile = StudentProfile(
            full_name=full_name,
            group=group,
            specialty=specialty,
            study_year=study_year,
        )
        payload = UserCreate(
            username=username,
            password=password,
            student_profile=student_profile,
        )
        service.register_user(payload)
    except ValidationError as exc:
        return _render_register_error(
            request,
            _first_validation_error(exc),
            username=username,
            full_name=full_name,
            group=group,
            specialty=specialty,
            study_year=study_year,
            status_code=status.HTTP_400_BAD_REQUEST,
        )
    except ValueError as exc:
        return _render_register_error(
            request,
            str(exc),
            username=username,
            full_name=full_name,
            group=group,
            specialty=specialty,
            study_year=study_year,
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    add_flash(
        request,
        "Реєстрацію завершено успішно. Увійдіть, щоб переглянути свою студентську візитку.",
        "success",
    )
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)


@router.get("/login", response_class=HTMLResponse, status_code=200, name="show_login")
async def show_login_page(
    request: Request,
    current_user: StoredUser | None = Depends(get_current_user),
):
    if current_user:
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    return _render_auth_template(
        request,
        "login.html",
        page_title="Вхід",
        form_data={"username": ""},
    )


@router.post("/login", response_class=HTMLResponse, status_code=200, name="login")
async def login_user(
    request: Request,
    username: Annotated[str, Form(...)],
    password: Annotated[str, Form(...)],
    service: AuthService = Depends(get_auth_service),
):
    try:
        payload = UserLogin(username=username, password=password)
    except ValidationError as exc:
        return _render_auth_template(
            request,
            "login.html",
            page_title="Вхід",
            error=_first_validation_error(exc),
            form_data={"username": username},
            status_code=status.HTTP_400_BAD_REQUEST,
        )

    user = service.authenticate_user(payload.username, payload.password)
    if user is None:
        return _render_auth_template(
            request,
            "login.html",
            page_title="Вхід",
            error="Невірний username або password.",
            form_data={"username": username},
            status_code=status.HTTP_401_UNAUTHORIZED,
        )

    request.session["username"] = user.username
    add_flash(
        request,
        "Вхід виконано успішно. На головній сторінці відображається ваша персональна візитка.",
        "success",
    )
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)


@router.post("/logout", status_code=303, name="logout")
async def logout_user(request: Request):
    request.session.clear()
    add_flash(request, "Ви вийшли з системи.", "info")
    return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)
