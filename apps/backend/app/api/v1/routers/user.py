import logging
from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status  # type: ignore
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import (
    require_admin_or_manager,
    require_roles,
)
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.user_dtos import (
    ApplicationUserCreateRequestDto,
    ApplicationUserPaginationResponseDto,
    ApplicationUserResponseDto,
    ApplicationUserUpdateRequestDto,
)
from app.application.services.user_service_impl import ApplicationUserServiceImpl
from app.core.dependencies import (
    UserServiceProvider,
    getUserService,
    getUserServiceProvider,
)
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Users"],
)


@router.get(
    "",
    response_model=ApplicationUserPaginationResponseDto,
)
def get_users(
    page: int = Query(1, ge=1),
    countPerPage: int = Query(1000, ge=1),
    search: Optional[str] = Query(None, description="Search by first name, last name, or email"),
    sortBy: Optional[str] = Query(None, description="Sort by column. e.g. 'created_at:asc'"),
    expand: bool = Query(False, description="Include expanded data like jobs"),
    deleted: bool = Query(False, description="Include soft-deleted users"),
    roles: Optional[List[str]] = Query(None, description="Filter by user roles. e.g. ['MANAGER', 'EDITOR']"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    application_user_service: ApplicationUserServiceImpl = Depends(getUserService),
):
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get paginated response from application service with all parameters
        paginated_response = application_user_service.get_users(
            page=page,
            countPerPage=countPerPage,
            search=search,
            sortBy=sortBy,
            expand=expand,
            deleted=deleted,
            roles=roles
        )

        # Return data directly
        return paginated_response
    except Exception as e:
        logger.error(f"Error retrieving users: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
                ModuleNotFoundError,
                ImportError,
                OSError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving users: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving users: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/{user_id}",
    response_model=ApplicationUserResponseDto,
    deprecated=True
)
def get_user(
    user_id: str,
    user=Depends(require_admin_or_manager()),
    application_user_service: ApplicationUserServiceImpl = Depends(getUserService),
):
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        user_result = application_user_service.get_user(user_id)

        # Return data directly
        return user_result
    except Exception as e:
        logger.error(f"Error retrieving user: {str(e)}")
        # Handle different error types
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="USER_404",
                    messages=[MessageDto(
                        message=f"User not found: {str(e)}"
                    )]
                ).dict(),
            )
        elif isinstance(
            e,
            (
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving user: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving user: {str(e)}"
                )]
            ).dict(),
        )


# creating user
@router.post(
    "",
    response_model=ApplicationUserResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_user(
    payload: ApplicationUserCreateRequestDto,
    user=Depends(require_admin_or_manager()),
    service_provider: UserServiceProvider = Depends(getUserServiceProvider),
):
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get services from provider
        application_user_service = service_provider.get_user_service()
        job_repository = service_provider.get_job_repository()

        # Implement role-based user creation restrictions
        current_user_role = user.role
        target_user_role = payload.role

        # Role-based user creation validation
        if current_user_role == UserRole.ADMINISTRATOR:
            # Admin can create Manager users only
            if target_user_role != UserRole.MANAGER:
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content=ErrorResponseDto(
                        code="ROLE_CREATION_FORBIDDEN",
                        messages=[MessageDto(
                            message=f"Administrator can only create Manager users, not {target_user_role}"
                        )]
                    ).dict(),
                )

            # For admin creating managers, no folder validation needed
            # Managers can be created without folder assignments

            # For managers, jobIds are optional since they get job access directly
            # No additional validation needed for jobIds when creating managers
        elif current_user_role == UserRole.MANAGER:
            # Manager can create Editor users only
            if target_user_role != UserRole.EDITOR:
                return JSONResponse(
                    status_code=status.HTTP_403_FORBIDDEN,
                    content=ErrorResponseDto(
                        code="ROLE_CREATION_FORBIDDEN",
                        messages=[MessageDto(
                            message=f"Manager can only create Editor users, not {target_user_role}"
                        )]
                    ).dict(),
                )

            # For editors created by managers, jobIds are now optional
            # Editors can be created without job assignments

            # For managers creating editors, validate job access only if jobIds are provided
            if payload.jobIds:
                # Check if all jobs exist
                for job_id in payload.jobIds:
                    job = job_repository.get_job(job_id)
                    if not job:
                        return JSONResponse(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            content=ErrorResponseDto(
                                code="JOB_NOT_FOUND",
                                messages=[MessageDto(
                                    message=f"Job with ID {job_id} does not exist"
                                )]
                            ).dict(),
                        )

            # Editors should not have direct folder assignments (they get folder access through jobs)
        else:
            # Other roles cannot create users
            return JSONResponse(
                status_code=status.HTTP_403_FORBIDDEN,
                content=ErrorResponseDto(
                    code="ROLE_CREATION_FORBIDDEN",
                    messages=[MessageDto(
                        message=f"Users with role {current_user_role} cannot create other users"
                    )]
                ).dict(),
            )

        # Create user using shared service
        created_user = application_user_service.create_user(payload)

        # Return data directly
        return created_user
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")

        # Specifically handle job-related errors
        error_message = str(e).lower()
        if "job with id" in error_message and "does not exist" in error_message:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="JOB_NOT_FOUND",
                    messages=[MessageDto(
                        message=str(e)
                    )]
                ).dict(),
            )
        # Handle user email duplication
        if "user with this email already exists" in error_message:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EMAIL_ALREADY_EXISTS",
                    messages=[MessageDto(message=str(e))]
                ).dict(),
            )
        # Handle all other specified error types
        if isinstance(
            e,
            (
                ValueError,
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                ImportError,
                ModuleNotFoundError,
                RuntimeError,
                RecursionError,
                ArithmeticError,
                ZeroDivisionError,
                OverflowError,
                FloatingPointError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating user: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error creating user: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{user_id}",
    response_model=ApplicationUserResponseDto,
)
def partial_update_user(
    user_id: str,
    payload: ApplicationUserUpdateRequestDto,
    user=Depends(require_admin_or_manager()),
    service_provider: UserServiceProvider = Depends(getUserServiceProvider),
):
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get services from provider
        application_user_service = service_provider.get_user_service()
        job_repository = service_provider.get_job_repository()

        # Role-based job validation for managers
        if user.role == UserRole.MANAGER and payload.jobIds is not None:
            # Check if all jobs exist
            if payload.jobIds:
                for job_id in payload.jobIds:
                    job = job_repository.get_job(job_id)
                    if not job:
                        return JSONResponse(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            content=ErrorResponseDto(
                                code="JOB_NOT_FOUND",
                                messages=[MessageDto(
                                    message=f"Job with ID {job_id} does not exist"
                                )]
                            ).dict(),
                        )

        # Update user using shared service
        updated_user = application_user_service.update_user(user_id, payload)

        # Return data directly
        return updated_user
    except Exception as e:
        logger.error(f"Error updating user: {str(e)}")
        # Handle different error types
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="USER_404",
                    messages=[MessageDto(
                        message=f"User not found: {str(e)}"
                    )]
                ).dict(),
            )
        error_message = str(e).lower()
        # Handle user email duplication
        if "user with this email already exists" in error_message:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EMAIL_ALREADY_EXISTS",
                    messages=[MessageDto(message=str(e))]
                ).dict(),
            )
        elif isinstance(
            e,
            (
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                RecursionError,
                ArithmeticError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating user: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error updating user: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_200_OK,
)
def delete_user(
    user_id: str,
    user=Depends(require_admin_or_manager()),
    application_user_service: ApplicationUserServiceImpl = Depends(getUserService),
):
    """
    Hard delete a user by completely removing the record.

    This endpoint performs a hard delete (completely removes the record from the database).
    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Delete the user directly without checking if it's soft-deleted first
        application_user_service.delete_user(user_id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting user: {str(e)}")
        # Handle all the error types
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="USER_404",
                    messages=[MessageDto(
                        message=f"User not found: {str(e)}"
                    )]
                ).dict(),
            )
        elif isinstance(
            e,
            (
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting user: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting user: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "/{user_id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete a user",
    description="Soft deletes a user by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_user(
    user_id: str,
    user=Depends(require_admin_or_manager()),
    application_user_service: ApplicationUserServiceImpl = Depends(getUserService),
):
    """
    Soft delete a user by setting its deleted_at timestamp.

    This endpoint explicitly performs a soft delete operation
    (sets the deleted_at timestamp instead of removing the record).
    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        application_user_service.soft_delete_user(user_id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error soft-deleting user: {str(e)}")
        # Handle all the error types
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="USER_404",
                    messages=[MessageDto(
                        message=f"User not found: {str(e)}"
                    )]
                ).dict(),
            )
        elif isinstance(
            e,
            (
                TypeError,
                KeyError,
                AttributeError,
                IndexError,
                NameError,
                UnboundLocalError,
                RuntimeError,
                AssertionError,
            ),
        ):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="USER_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft-deleting user: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="USER_ERROR",
                messages=[MessageDto(
                    message=f"Error soft-deleting user: {str(e)}"
                )]
            ).dict(),
        )
