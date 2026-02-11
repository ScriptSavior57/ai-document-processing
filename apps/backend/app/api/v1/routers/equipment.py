import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status  # type: ignore
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_job_access, require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.equipment_dtos import (
    ApplicationEquipmentCreateRequestDto,
    ApplicationEquipmentExportResponseDto,
    ApplicationEquipmentFilterDto,
    ApplicationEquipmentListRequestDto,
    ApplicationEquipmentPaginatedResponseDto,
    ApplicationEquipmentPaginationDto,
    ApplicationEquipmentResponseDto,
    ApplicationEquipmentSoftDeleteRequestDto,
    ApplicationEquipmentUpdateRequestDto,
)
from app.application.services.equipment_service_impl import (
    ApplicationEquipmentServiceImpl,
)
from app.core.dependencies import getEquipmentService
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Equipment"])


@router.get(
    "",
    response_model=ApplicationEquipmentPaginatedResponseDto,
    summary="Get all equipment with pagination",
    description="Returns a paginated list of equipment. Requires EDITOR or MANAGER role.",
)
def get_equipment(
    search: Optional[str] = Query(None, description="Search equipment by name"),
    jobId: str = Query(..., description="Filter by job ID (required)"),
    generationId: Optional[str] = Query(None, description="Filter by generation ID"),
    figureId: Optional[str] = Query(None, description="Filter by figure ID"),
    roomId: Optional[str] = Query(None, description="Filter by room ID"),
    deleted: bool = Query(False, description="Include deleted equipment"),
    expand: bool = Query(False, description="Expand relationships"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(10, ge=1, le=100, description="Number of items per page"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Get list of equipment with pagination and filtering.

    Requires EDITOR or MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter and pagination DTOs
        # Note: expand parameter is kept for API compatibility but ignored in logic
        filter_dto = ApplicationEquipmentFilterDto(
            search=search,
            jobId=jobId,
            generationId=generationId,
            figureId=figureId,
            roomId=roomId,
            deleted=deleted,
        )

        pagination_dto = ApplicationEquipmentPaginationDto(
            page=page,
            countPerPage=countPerPage,
        )

        request_dto = ApplicationEquipmentListRequestDto(
            pagination=pagination_dto,
            filter=filter_dto
            if any(field is not None for field in filter_dto.dict().values())
            else None,
        )

        # Use injected service
        equipment = equipment_service.get_equipments(request_dto)

        # Return data directly
        return equipment
    except Exception as e:
        logger.error(f"Error retrieving equipment: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/export",
    response_model=ApplicationEquipmentExportResponseDto,
    summary="Export all equipments for a job",
    description="Export all equipments data for a specific job. Requires appropriate role access.",
)
def export_equipments(
    jobId: str = Query(..., description="Job ID to export equipments for"),
    user=Depends(require_job_access("jobId")),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """Export all equipments for a specific job"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Export equipments using the application service
        result = equipment_service.export_equipments_by_job_id(jobId)
        return result

    except ValueError as e:
        logger.error(f"Error exporting equipments for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="JOB_404",
                messages=[MessageDto(message=f"Job with ID {jobId} not found or no equipments available")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error exporting equipments for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_EXPORT_ERROR",
                messages=[MessageDto(message=f"Error exporting equipments: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{equipment_id}",
    response_model=ApplicationEquipmentResponseDto,
    summary="Get equipment by ID",
    description="Returns an Equipment. Requires EDITOR or MANAGER role.",
)
def get_equipment_by_id(
    equipment_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Get an equipment by ID.

    Requires EDITOR or MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service - no longer using expanded version
        equipment = equipment_service.get_equipment(equipment_id)

        # Return data directly
        return equipment
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="EQUIPMENT_404",
                messages=[MessageDto(
                    message=f"Equipment not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving equipment: {str(e)}")
        # Handle different error types
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError,
                     NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationEquipmentResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new equipment",
    description="Creates a new Equipment. Requires EDITOR or MANAGER role.",
)
def create_equipment(
    equipment: ApplicationEquipmentCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Create a new Equipment.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        created_equipment = equipment_service.create_equipment(equipment)

        # Return data directly
        return created_equipment
    except Exception as e:
        logger.error(f"Error creating equipment: {str(e)}")
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error creating equipment: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{equipment_id}",
    response_model=ApplicationEquipmentResponseDto,
    summary="Update an equipment",
    description="Updates an existing Equipment. Requires EDITOR or MANAGER role.",
)
def update_equipment(
    equipment_id: str,
    equipment: ApplicationEquipmentUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Update an existing Equipment.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        updated_equipment = equipment_service.update_equipment(
            equipment_id, equipment
        )

        # Return data directly
        return updated_equipment
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="EQUIPMENT_404",
                messages=[MessageDto(
                    message=f"Equipment not found: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating equipment: {str(e)}")
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                       NameError, UnboundLocalError, RuntimeError, RecursionError,
                       ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error updating equipment: {str(e)}"
                )]
            ).dict(),
        )

@router.post(
    "/{equipment_id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete an equipment",
    description="Soft deletes an equipment by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_equipment(
    equipment_id: str,
    _: ApplicationEquipmentSoftDeleteRequestDto = None,
    user=Depends(require_roles(UserRole.MANAGER)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Soft delete an equipment by ID using POST method.

    This sets the deleted_at timestamp instead of removing the record from the database.

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        equipment_service.soft_delete_equipment(equipment_id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error soft deleting equipment: {str(e)}")
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="EQUIPMENT_404",
                    messages=[MessageDto(
                        message=f"Equipment not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "foreign key" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot soft delete equipment: {str(e)}"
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
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting equipment: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{equipment_id}",
    status_code=status.HTTP_200_OK,
    summary="Delete an equipment",
    description="Performs a soft delete on an Equipment. Requires MANAGER role.",
)
def delete_equipment(
    equipment_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    equipment_service: ApplicationEquipmentServiceImpl = Depends(getEquipmentService),
):
    """
    Delete an equipment by ID (soft delete).

    This is the standard REST DELETE operation that performs a soft delete
    (sets the deleted_at timestamp instead of removing the record).

    Requires MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service - calling the main delete method instead of deprecated soft_delete
        equipment_service.delete_equipment(equipment_id)

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting equipment: {str(e)}")
        # Handle error message based on content
        error_message = str(e).lower()

        if "not found" in error_message:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="EQUIPMENT_404",
                    messages=[MessageDto(
                        message=f"Equipment not found: {str(e)}"
                    )]
                ).dict(),
            )

        if "foreign key" in error_message or "constraint" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot delete equipment: {str(e)}"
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
                    code="EQUIPMENT_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting equipment: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="EQUIPMENT_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting equipment: {str(e)}"
                )]
            ).dict(),
        )
