import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.generation_dtos import (
    ApplicationGenerationCreateRequestDto,
    ApplicationGenerationFilterDto,
    ApplicationGenerationListRequestDto,
    ApplicationGenerationPaginationDto,
    ApplicationGenerationPaginationResponseDto,
    ApplicationGenerationResponseDto,
    ApplicationGenerationUpdateRequestDto,
)
from app.application.services.generation_service_impl import (
    ApplicationGenerationServiceImpl,
)
from app.core.dependencies import getGenerationService
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Generations"])


@router.get(
    "",
    response_model=ApplicationGenerationPaginationResponseDto,
)
def get_generations(
    jobId: Optional[str] = Query(None, description="Filter by job ID"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(10, ge=1, le=100, description="Count per page"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """
    Get list of generations with pagination and filtering.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Prepare request DTOs
        pagination = ApplicationGenerationPaginationDto(
            page=page,
            countPerPage=countPerPage,
        )

        filter_params = None
        if jobId:
            filter_params = ApplicationGenerationFilterDto(
                jobId=jobId
            )

        request = ApplicationGenerationListRequestDto(
            pagination=pagination,
            filter=filter_params,
        )

        # Get paginated generations using injected service
        response = service.get_generations_paginated(request)

        # Return data directly
        return response
    except Exception as e:
        logger.error(f"Error retrieving generations: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving generations: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving generations: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/{generation_id}",
    response_model=ApplicationGenerationResponseDto,
)
def get_generation(
    generation_id: str,
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """
    Get a generation by ID.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Get generation by ID using injected service
        generation = service.get_generation(generation_id)

        if not generation:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message="Generation not found"
                    )]
                ).dict(),
            )

        # Return data directly
        return generation
    except Exception as e:
        logger.error(f"Error retrieving generation: {str(e)}")
        # Handle different error types
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message=f"Generation not found: {str(e)}"
                    )]
                ).dict(),
            )
        elif isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving generation: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving generation: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationGenerationResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_generation(
    generation: ApplicationGenerationCreateRequestDto,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """
    Create a new generation.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create generation using injected service
        created_generation = service.create_generation(generation)

        # Return data directly
        return created_generation
    except Exception as e:
        logger.error(f"Error creating generation: {str(e)}")
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating generation: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error creating generation: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{generation_id}",
    response_model=ApplicationGenerationResponseDto,
)
def update_generation(
    generation_id: str,
    generation: ApplicationGenerationUpdateRequestDto,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """Partially update an existing generation."""
    # If user is a JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Update generation using injected service
        updated_generation = service.update_generation(generation_id, generation)

        if not updated_generation:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message="Generation not found"
                    )]
                ).dict(),
            )

        # Return data directly
        return updated_generation
    except Exception as e:
        logger.error(f"Error updating generation: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, ValueError):
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message=f"Generation not found: {str(e)}"
                    )]
                ).dict(),
            )
        elif isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, RecursionError,
                        ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating generation: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error updating generation: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{generation_id}",
    status_code=status.HTTP_200_OK,
)
def delete_generation(
    generation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """Delete a generation by ID (hard delete)."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Delete generation using injected service
        success = service.delete_generation(generation_id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message="Generation not found"
                    )]
                ).dict(),
            )

        # Return None for successful delete
        return None
    except ValueError as e:
        error_message = str(e).lower()
        logger.warning(f"Generation deletion failed: {error_message}")

        # Check if error is related to foreign key constraint or relationship
        if "foreign key" in error_message or "constraint" in error_message or "associated" in error_message or "relationship" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot delete generation: {str(e)}"
                    )]
                ).dict(),
            )
        elif "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message=f"Generation not found: {str(e)}"
                    )]
                ).dict(),
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting generation: {str(e)}"
                    )]
                ).dict(),
            )
    except Exception as e:
        logger.error(f"Error deleting generation: {str(e)}")
        # Handle a wider range of errors
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting generation: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting generation: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "/{generation_id}/soft-delete",
    status_code=status.HTTP_200_OK,
)
def soft_delete_generation(
    generation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationGenerationServiceImpl = Depends(getGenerationService),
):
    """Soft delete a generation by setting deleted_at."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Soft delete generation using injected service
        success = service.soft_delete_generation(generation_id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message="Generation not found"
                    )]
                ).dict(),
            )

        # Return None for successful delete
        return None
    except ValueError as e:
        error_message = str(e).lower()
        logger.warning(f"Generation soft deletion failed: {error_message}")

        # Check if error is related to foreign key constraint or relationship
        if "foreign key" in error_message or "constraint" in error_message or "associated" in error_message or "relationship" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot soft delete generation: {str(e)}"
                    )]
                ).dict(),
            )
        elif "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="GENERATION_404",
                    messages=[MessageDto(
                        message=f"Generation not found: {str(e)}"
                    )]
                ).dict(),
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting generation: {str(e)}"
                    )]
                ).dict(),
            )
    except Exception as e:
        logger.error(f"Error soft deleting generation: {str(e)}")
        # Handle a wider range of errors
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="GENERATION_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting generation: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="GENERATION_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting generation: {str(e)}"
                )]
            ).dict(),
        )
