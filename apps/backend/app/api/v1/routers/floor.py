import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_job_access, require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.floor_dtos import (
    ApplicationFloorCreateRequestDto,
    ApplicationFloorExpandedResponseDto,
    ApplicationFloorExportResponseDto,
    ApplicationFloorFilterDto,
    ApplicationFloorListRequestDto,
    ApplicationFloorPaginatedResponseDto,
    ApplicationFloorResponseDto,
    ApplicationFloorUpdateRequestDto,
)
from app.application.services.floor_service_impl import ApplicationFloorService
from app.core.dependencies import getFloorService
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Floors"])


@router.get(
    "",
    response_model=ApplicationFloorPaginatedResponseDto,
    summary="Get all floors with pagination",
    description="Returns a paginated list of floors. Requires MANAGER role.",
)
def get_floors(
    search: Optional[str] = Query(None, description="Search by floor name"),
    jobId: str = Query(..., description="Filter by job ID (required)"),
    generationId: Optional[str] = Query(None, description="Filter by generation ID"),
    deleted: bool = Query(False, description="Include deleted floors"),
    expand: bool = Query(False, description="Expand relationships"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=5000, description="Number of items per page"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Get list of floors with pagination and filtering.

    Requires EDITOR or MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if any([search, jobId, generationId, deleted, expand]):
            filter_dto = ApplicationFloorFilterDto(
                search=search,
                # floorNumber=floorNumber,
                jobId=jobId,
                # generationId=generationId,
                deleted=deleted,
                expand=expand,
            )

        # Create request DTO with pagination and filter
        request_dto = ApplicationFloorListRequestDto(
            page=page,
            countPerPage=countPerPage,
            filter=filter_dto,
        )

        # Get floors with pagination using injected service
        paginated_response = floor_service.get_floors(request_dto)

        # Return data directly
        return paginated_response
    except Exception as e:
        logger.error(f"Error retrieving floors: {str(e)}", exc_info=True)
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving floors: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving floors: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/export",
    response_model=ApplicationFloorExportResponseDto,
    summary="Export all floors for a job",
    description="Export all floors data for a specific job. Requires appropriate role access.",
)
def export_floors(
    jobId: str = Query(..., description="Job ID to export floors for"),
    user=Depends(require_job_access("jobId")),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """Export all floors for a specific job"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Export floors using the application service
        result = floor_service.export_floors_by_job_id(jobId)
        return result

    except ValueError as e:
        logger.error(f"Error exporting floors for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="JOB_404",
                messages=[MessageDto(message=f"Job with ID {jobId} not found or no floors available")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error exporting floors for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_EXPORT_ERROR",
                messages=[MessageDto(message=f"Error exporting floors: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{id}",
    response_model=ApplicationFloorExpandedResponseDto,
    summary="Get floor by ID",
    description="Returns a floor with expanded data. Requires EDITOR or MANAGER role.",
)
def get_floor(
    id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Get a floor by ID with expanded data including related entities.

    Requires EDITOR or MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service (now synchronous)
        floor = floor_service.get_floor_expanded(id)

        # Return data directly
        return floor
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="FLOOR_404",
                messages=[MessageDto(
                    message=f"Floor not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving floor: {str(e)}")
        # Handle different error types
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                     NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving floor: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving floor: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationFloorResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new floor",
    description="Creates a new floor. Requires EDITOR or MANAGER role.",
)
def create_floor(
    floor: ApplicationFloorCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Create a new floor.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create floor using injected service
        created_floor = floor_service.create_floor(floor)

        # Return data directly
        return created_floor
    except Exception as e:
        logger.error(f"Error creating floor: {str(e)}")
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating floor: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error creating floor: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{id}",
    response_model=ApplicationFloorResponseDto,
    summary="Update a floor",
    description="Updates an existing floor. Requires EDITOR or MANAGER role.",
)
def update_floor(
    id: str,
    floor: ApplicationFloorUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Update an existing floor.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Update floor using injected service
        updated_floor = floor_service.update_floor(id, floor)

        # Return data directly
        return updated_floor
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="FLOOR_404",
                messages=[MessageDto(
                    message=f"Floor not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating floor: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                       NameError, UnboundLocalError, RuntimeError, RecursionError,
                       ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating floor: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error updating floor: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "/{id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete a floor",
    description="Soft deletes a floor by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_floor(
    id: str,
    user=Depends(require_roles( UserRole.MANAGER)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Soft delete a floor by ID using POST method.

    This sets the deleted_at timestamp instead of removing the record from the database.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Soft delete floor using injected service
        floor_service.soft_delete_floor(id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error soft deleting floor: {str(e)}", exc_info=True)
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="FLOOR_404",
                    messages=[MessageDto(
                        message=f"Floor not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "associated" in error_message or "dependent" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot soft delete floor: {str(e)}"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                       UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                       PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting floor: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting floor: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a floor",
    description="Performs a soft delete on a floor. Requires MANAGER role.",
)
def delete_floor(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    floor_service: ApplicationFloorService = Depends(getFloorService),
):
    """
    Delete a floor by ID (soft delete).

    This is the standard REST DELETE operation that performs a soft delete
    (sets the deleted_at timestamp instead of removing the record).

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Delete floor using injected service
        floor_service.delete_floor(id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting floor: {str(e)}", exc_info=True)
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="FLOOR_404",
                    messages=[MessageDto(
                        message=f"Floor not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "associated" in error_message or "dependent" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot delete floor: {str(e)}"
                    )]
                ).dict(),
            )

        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                       UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                       PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="FLOOR_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting floor: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="FLOOR_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting floor: {str(e)}"
                )]
            ).dict(),
        )
