from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.dependencies import build_context, require_role, templates
from app.models import StoredUser, UserRole


router = APIRouter(prefix="/user", tags=["User"])


@router.get("", response_class=HTMLResponse, status_code=200, name="user_dashboard")
async def user_dashboard(
    request: Request,
    current_user: StoredUser = Depends(require_role(UserRole.USER)),
):
    return templates.TemplateResponse(
        request=request,
        name="user_dashboard.html",
        context=build_context(
            request,
            page_title="Кабінет користувача",
            dashboard_user=current_user,
        ),
    )
