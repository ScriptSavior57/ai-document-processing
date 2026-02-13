import logging
from typing import Union

from fastapi import APIRouter, Depends, Response, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer  # type: ignore

from app.api.v1.middlewares.auth_middleware import (
    get_current_user,
    public,
    require_roles,
)
from app.application.dtos.auth_dtos import (
    ApplicationAuthLoginRequestDto,
    ApplicationAuthLoginResponseDto,
)
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.user_dtos import ApplicationUserResponseDto
from app.application.services.user_service_impl import ApplicationUserServiceImpl
from app.core.config import get_config
from app.core.dependencies import getUserService
from app.core.jwt import create_access_token
from app.shared.types.enums import UserRole

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/login", scheme_name="bearerAuth")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Authentication"])


@router.post(
    "/login",
    response_model=ApplicationAuthLoginResponseDto,
    summary="Login",
)
def login(
    request: ApplicationAuthLoginRequestDto,
    response: Response,
    application_user_service: ApplicationUserServiceImpl = Depends(getUserService),
) -> ApplicationAuthLoginResponseDto:

    user = application_user_service.user_by_email(request.email)
    if user is None:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="404",
                messages=[MessageDto(message="User not found")]
            ).dict(),
        )

    # Access domain service through the application service
    verify_success = application_user_service._domain_service.verify_credential(
        user.id, request.password
    )
    if not verify_success:
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content=ErrorResponseDto(
                code="401",
                messages=[MessageDto(message="Invalid credentials")]
            ).dict(),
        )

    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=get_config().auth.access_token_expire_minutes,
        expires=get_config().auth.access_token_expire_minutes,
        samesite="Lax",
        secure=True,
    )

    return ApplicationAuthLoginResponseDto(
        tokenType="Bearer",
        accessToken=access_token,
        user=user,
    )


@router.get(
    "/me",
    response_model=ApplicationUserResponseDto,
    summary="Get current user information",
)
def me(
    current_user: Union[ApplicationUserResponseDto, JSONResponse] = Depends(get_current_user),
) -> Union[ApplicationUserResponseDto, JSONResponse]:
    """
    Get current authenticated user information.

    Returns:
        Current user data based on the provided access token
    """
    # If we received a JSONResponse from get_current_user, just return it
    if isinstance(current_user, JSONResponse):
        return current_user

    return current_user


@router.get(
    "/logout",
    response_model=None,
    summary="Logout",
    description="Performs logout.",
)
def logout(response: Response):
    """Logout the user by deleting the access token cookie."""

    response.delete_cookie(key="access_token", path="/")
    return None


@router.get(
    "/administrator-protected",
    summary="Administrator Protected",
    description="API that requires administrator permissions.",
)
def administrator_protected_route(
    user=Depends(require_roles(UserRole.ADMINISTRATOR)),
):
    # If we received a JSONResponse from require_roles, just return it
    if isinstance(user, JSONResponse):
        return user
    return {"message": "You are authenticated as an administrator!"}


@router.get(
    "/manager-protected",
    summary="Manager Protected",
    description="API that requires manager permissions.",
)
def manager_protected_route(user=Depends(require_roles(UserRole.MANAGER))):
    # If we received a JSONResponse from require_roles, just return it
    if isinstance(user, JSONResponse):
        return user
    return {"message": "You are authenticated as a manager!"}


@router.get(
    "/editor-protected",
    summary="Editor Protected",
    description="API that requires editor permissions.",
)
def editor_protected_route(user=Depends(require_roles(UserRole.EDITOR))):
    # If we received a JSONResponse from require_roles, just return it
    if isinstance(user, JSONResponse):
        return user
    return {"message": "You are authenticated as a editor!"}


@router.get(
    "/public",
    summary="Public API",
    description="Public API.",
)
@public
def public_route():
    return {"message": "This is a public endpoint!"}
