from typing import Any

from fastapi import Depends, HTTPException, Request, status
from fastapi.templating import Jinja2Templates

from app.config import settings
from app.models import StoredUser, UserRole
from app.services.auth_service import AuthService


templates = Jinja2Templates(directory=str(settings.templates_dir))
auth_service = AuthService(settings.users_file)


def get_auth_service() -> AuthService:
    return auth_service


def add_flash(request: Request, message: str, category: str = "info") -> None:
    request.session["flash"] = {"message": message, "category": category}


def pop_flash(request: Request) -> dict[str, str] | None:
    return request.session.pop("flash", None)


def get_current_user(
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> StoredUser | None:
    username = request.session.get("username")
    if not username:
        return None

    user = service.get_user(username)
    if user is None:
        request.session.clear()
    return user


def require_authenticated_user(
    current_user: StoredUser | None = Depends(get_current_user),
) -> StoredUser:
    if current_user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Для доступу до сторінки потрібно увійти в систему.",
        )
    return current_user


def require_role(required_role: UserRole):
    def dependency(
        current_user: StoredUser = Depends(require_authenticated_user),
    ) -> StoredUser:
        if current_user.role != required_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="У вас немає прав для перегляду цієї сторінки.",
            )
        return current_user

    return dependency


def build_context(request: Request, **extra: Any) -> dict[str, Any]:
    current_user = get_current_user(request, auth_service)
    context: dict[str, Any] = {
        "request": request,
        "current_user": current_user,
        "flash": pop_flash(request),
        "app_name": settings.app_name,
        "app_description": settings.app_description,
    }
    context.update(extra)
    return context
