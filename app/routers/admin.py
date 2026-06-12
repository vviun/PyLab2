from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.dependencies import build_context, get_auth_service, require_role, templates
from app.models import StoredUser, UserRole
from app.services.auth_service import AuthService


router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("", response_class=HTMLResponse, status_code=200, name="admin_dashboard")
async def admin_dashboard(
    request: Request,
    current_user: StoredUser = Depends(require_role(UserRole.ADMIN)),
    service: AuthService = Depends(get_auth_service),
):
    users = service.list_users()
    return templates.TemplateResponse(
        request=request,
        name="admin_dashboard.html",
        context=build_context(
            request,
            page_title="Панель адміністратора",
            dashboard_user=current_user,
            users=users,
        ),
    )
