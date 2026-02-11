#
"""
This is Decorator for Authentication and Authorization
"""

import logging
from typing import Callable, List, Optional, Union

from fastapi import Depends, Request, status
from fastapi.responses import JSONResponse
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.user_dtos import ApplicationUserResponseDto
from app.application.services.user_service_impl import ApplicationUserServiceImpl
from app.core.jwt import decode_access_token
from app.db.session import get_db
from app.shared.types.enums import JobUserType, UserRole

logger = logging.getLogger(__name__)


# Helper function to get current user from token
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/login",
    scheme_name="bearerAuth"
)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> Optional[ApplicationUserResponseDto]:
    try:
        if not token:
            logger.error("No token provided")
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content=ErrorResponseDto(
                    code="401",
                    messages=[MessageDto(message="No token provided")]
                ).dict(),
            )

        payload = decode_access_token(token)
        if isinstance(payload, JSONResponse):
            return payload
        logger.info(f"Decoded payload: {payload}")
        user_id = payload.get("sub")
        if not user_id:
            logger.error("No user_id found in token payload")
            return JSONResponse(
                status_code=status.HTTP_401_UNAUTHORIZED,
                content=ErrorResponseDto(
                    code="401",
                    messages=[MessageDto(message="No user_id found in token payload")]
                ).dict(),
            )

        # Create service instance with db session
        application_user_service = ApplicationUserServiceImpl(db_session=db)

        user = application_user_service.get_user(user_id)
        if not user:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="404",
                    messages=[MessageDto(message="User not found")]
                ).dict(),
            )

        return user

    except Exception as e:
        logger.error(f"Error getting current user: {e}")
        # Handle known error types with appropriate messages
        if isinstance(e, (ValueError, TypeError, AttributeError, KeyError,
                          IndexError, NameError, UnboundLocalError, RuntimeError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="400",
                    messages=[MessageDto(message=f"Invalid authentication credentials: {str(e)}")]
                ).dict(),
            )
        # For unknown errors, still return JSONResponse
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="500",
                messages=[MessageDto(message=f"Error getting current user: {str(e)}")]
            ).dict(),
        )


# Helper function to get user details including role - DEPRECATED
# This function is redundant since get_current_user already returns full user details
def get_user_details(
    auth_model: Union[ApplicationUserResponseDto, JSONResponse] = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Union[ApplicationUserResponseDto, JSONResponse]:
    """
    DEPRECATED: This function is redundant since get_current_user already returns full user details.
    Use get_current_user directly instead.
    """
    if isinstance(auth_model, JSONResponse):
        return auth_model

    logger.warning("get_user_details is deprecated. Use get_current_user directly.")
    return auth_model


# For public endpoints that don't require authentication
def public(func: Callable):
    """Decorator for public endpoints (no authentication required)"""
    return func


# Role-checking dependency that can be used in endpoints
def require_roles(*roles: UserRole):
    """
    Dependency for checking if the authenticated user has one of the required roles.

    Example usage:
        @router.get("/admin-only")
        def admin_only(user = Depends(require_roles(UserRole.ADMINISTRATOR))):
            return {"message": "You have admin access"}
    """

    def role_checker(
        current_user: Union[ApplicationUserResponseDto, JSONResponse] = Depends(get_current_user),
    ) -> Union[ApplicationUserResponseDto, JSONResponse]:
        # If we received a JSONResponse from get_current_user, just return it
        if isinstance(current_user, JSONResponse):
            return current_user

        try:
            # If roles are specified and user's role is not in the allowed roles, return error response
            if roles and current_user.role not in roles:
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content=ErrorResponseDto(
                        code="403",
                        messages=[
                            MessageDto(
                                code="FORBIDDEN_403",
                                message=f"User with role {current_user.role} does not have permission to access this resource",
                            )
                        ],
                    ).dict(),
                )

            return current_user  # Return the user so endpoints can use it if needed
        except Exception as e:
            logger.error(f"Role checking error: {e}")
            # Handle more comprehensive list of errors
            if isinstance(
                e,
                (
                    ValueError,
                    TypeError,
                    AttributeError,
                    KeyError,
                    IndexError,
                    NameError,
                    UnboundLocalError,
                    RuntimeError,
                    RecursionError,
                    ArithmeticError,
                    AssertionError,
                    ImportError,
                    ModuleNotFoundError,
                    OSError,
                    IOError,
                    FileNotFoundError,
                    PermissionError,
                    IsADirectoryError,
                ),
            ):
                return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content=ErrorResponseDto(
                        code="400",
                        messages=[
                            MessageDto(
                                code="ROLE_ERROR",
                                message=f"Role checking error: {str(e)}"
                            )
                        ],
                    ).dict(),
                )
            # For unknown errors, still return JSONResponse
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=ErrorResponseDto(
                    code="500",
                    messages=[MessageDto(message=f"Role checking error: {str(e)}")]
                ).dict(),
            )

    return role_checker


# Job-context authorization functions
def require_job_access(job_param: str = "job_id", allowed_relations: Optional[List[JobUserType]] = None):
    """
    Dependency for checking if the authenticated user has access to a specific job.

    For ADMINISTRATOR and MANAGER: Always allowed
    For EDITOR: Must have job-user relation (JOB_PJC or STAFF) to the specified job

    Args:
        job_param: Name of the path or query parameter containing the job ID
        allowed_relations: List of JobUserType relations allowed. If None, any relation is allowed.

    Example usage:
        # Path parameter
        @router.get("/jobs/{job_id}/data")
        def get_job_data(
            job_id: str,
            user = Depends(require_job_access("job_id", [JobUserType.JOB_PJC, JobUserType.STAFF]))
        ):
            return {"data": "..."}

        # Query parameter
        @router.get("/drawings")
        def get_drawings(
            jobId: str = Query(...),
            user = Depends(require_job_access("jobId"))
        ):
            return {"drawings": "..."}
    """
    if allowed_relations is None:
        allowed_relations = [JobUserType.PJC, JobUserType.JOB_PJC, JobUserType.STAFF]

    def job_access_checker(
        request: Request,
        current_user: Union[ApplicationUserResponseDto, JSONResponse] = Depends(get_current_user),
        db: Session = Depends(get_db),
    ) -> Union[ApplicationUserResponseDto, JSONResponse]:
        # If we received a JSONResponse from get_current_user, just return it
        if isinstance(current_user, JSONResponse):
            return current_user

        try:
            # ADMINISTRATOR and MANAGER have access to all jobs
            if current_user.role in [UserRole.ADMINISTRATOR, UserRole.MANAGER]:
                return current_user

            # For EDITOR, check job-user relation
            if current_user.role == UserRole.EDITOR:
                # Extract job_id from path parameters first, then query parameters
                job_id = request.path_params.get(job_param)
                if not job_id:
                    # Try query parameters if not found in path
                    job_id = request.query_params.get(job_param)

                if not job_id:
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content=ErrorResponseDto(
                            code="400",
                            messages=[MessageDto(message=f"Job ID parameter '{job_param}' not found in path or query parameters")]
                        ).dict(),
                    )

                # Check job-user relation
                from app.infrastructure.repositories.job_repository_impl import (
                    JobRepositoryImpl,
                )
                job_repository = JobRepositoryImpl(db)
                relation_type = job_repository.get_user_job_relation_type(job_id, current_user.id)

                if relation_type is None or relation_type not in allowed_relations:
                    return JSONResponse(
                        status_code=status.HTTP_403_FORBIDDEN,
                        content=ErrorResponseDto(
                            code="403",
                            messages=[MessageDto(
                                message="You don't have permission to access this job"
                            )]
                        ).dict(),
                    )

                return current_user

            # Other roles not allowed
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content=ErrorResponseDto(
                    code="403",
                    messages=[MessageDto(
                        message=f"Role {current_user.role} does not have permission to access jobs"
                    )]
                ).dict(),
            )

        except Exception as e:
            logger.error(f"Job access checking error: {e}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content=ErrorResponseDto(
                    code="500",
                    messages=[MessageDto(message=f"Job access checking error: {str(e)}")]
                ).dict(),
            )

    return job_access_checker


def require_job_management_access(job_param: str = "job_id"):
    """
    Dependency for checking if the authenticated user can manage a specific job.

    Allowed:
    - ADMINISTRATOR: Full access
    - MANAGER: Full access
    - EDITOR with JOB_PJC relation: Can manage buildings and staff

    Example usage:
        @router.post("/jobs/{job_id}/setup")
        def setup_job(
            job_id: str,
            user = Depends(require_job_management_access("job_id"))
        ):
            return {"message": "Setup complete"}
    """
    return require_job_access(job_param, [JobUserType.JOB_PJC])


def require_admin_or_manager():
    """
    Dependency for operations that require ADMINISTRATOR or MANAGER role only.

    Example usage:
        @router.post("/jobs")
        def create_job(user = Depends(require_admin_or_manager())):
            return {"message": "Job created"}
    """
    return require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)
