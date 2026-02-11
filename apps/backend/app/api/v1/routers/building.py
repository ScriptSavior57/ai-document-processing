import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.v1.middlewares.auth_middleware import require_job_access, require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.building_dtos import (
    ApplicationBuildingCreateRequestDto,
    ApplicationBuildingExpandResponseDto,
    ApplicationBuildingFilterDto,
    ApplicationBuildingListRequestDto,
    ApplicationBuildingPaginatedResponseDto,
    ApplicationBuildingPaginationDto,
    ApplicationBuildingResponseDto,
    ApplicationBuildingUpdateRequestDto,
)
from app.application.services.building_service_impl import (
    ApplicationBuildingServiceImpl,
)
from app.db.session import get_db
from app.shared.types.enums import JobUserType, UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Buildings"])


@router.get(
    "",
    response_model=ApplicationBuildingPaginatedResponseDto,
)
def get_buildings(
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(
        1000, ge=1, description="Number of items per page"
    ),
    search: Optional[str] = Query(
        None, description="Search text to filter buildings (searches in name field)"
    ),
    jobId: Optional[str] = Query(
        None, description="Filter buildings by job ID"
    ),
    sortBy: Optional[str] = Query(None, description="Sort by column. e.g. 'created_at:asc'"),
    expand: bool = Query(
        False, description="Include expanded data with related entities"
    ),
    deleted: bool = Query(
        False, description="Include soft-deleted buildings"
    ),
    user=Depends(require_roles(UserRole.MANAGER, UserRole.EDITOR)),
    db: Session = Depends(get_db),
):
    """
    Get paginated buildings with optional filtering.
    """
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)

        # Prepare request DTOs
        pagination = ApplicationBuildingPaginationDto(
            page=page,
            countPerPage=countPerPage,
        )

        filter_params = None
        if search or jobId:
            filter_params = ApplicationBuildingFilterDto(
                name=search,
                jobId=jobId,
            )

        request = ApplicationBuildingListRequestDto(
            pagination=pagination,
            filter=filter_params,
            sortBy=sortBy,
        )

        # Get paginated buildings
        result = building_service.get_buildings_paginated(request, expand, deleted, user.id, user.role)

        return ApplicationBuildingPaginatedResponseDto(
            items=result.items,
            meta=result.meta,
        )

    except Exception as e:
        logger.error(f"Error retrieving buildings: {e}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                    IndexError, NameError, UnboundLocalError, RuntimeError,
                    AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error retrieving buildings: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error retrieving buildings: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{building_id}",
    response_model=ApplicationBuildingExpandResponseDto,
    deprecated=True
)
def get_building(
    building_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    db: Session = Depends(get_db),
):
    """Get a building by ID with expanded related data."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        building = building_service.get_building(building_id)
        if not building:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="BUILDING_404",
                    messages=[MessageDto(message="Building not found")]
                ).dict(),
            )

        return building

    except Exception as e:
        logger.error(f"Error retrieving building: {e}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error retrieving building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error retrieving building: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationBuildingResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_building(
    building: ApplicationBuildingCreateRequestDto,
    user=Depends(require_roles(UserRole.MANAGER)),
    db: Session = Depends(get_db),
):
    """Create a new building."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        created_building = building_service.create_building(building)
        return created_building

    except Exception as e:
        logger.error(f"Error creating building: {e}", exc_info=True)
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error creating building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error creating building: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{building_id}",
    response_model=ApplicationBuildingResponseDto,
)
def update_building(
    building_id: str,
    building: ApplicationBuildingUpdateRequestDto,
    user=Depends(require_roles(UserRole.MANAGER)),
    db: Session = Depends(get_db),
):
    """Partially update an existing building."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        updated_building = building_service.update_building(building_id, building)
        if not updated_building:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="BUILDING_404",
                    messages=[MessageDto(message=f"Building with ID {building_id} not found")]
                ).dict(),
            )
        return updated_building

    except Exception as e:
        logger.error(f"Error updating building: {e}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        RecursionError, ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error updating building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error updating building: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{building_id}",
    response_model=None,
)
def delete_building(
    building_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    db: Session = Depends(get_db),
):
    """Hard delete a building by completely removing the record.

    This endpoint performs a hard delete (completely removes the record from the database).
    The building must already be soft-deleted before hard deletion.
    Use the soft-delete endpoint first for a safer approach.
    Requires MANAGER role.
    """
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use application service with proper session management
        building_service = ApplicationBuildingServiceImpl(db_session=db)

        # Use the application service to handle the delete logic
        success = building_service.hard_delete_building(building_id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="BUILDING_404",
                    messages=[MessageDto(message=f"Building with ID {building_id} not found or not soft-deleted")]
                ).dict(),
            )

        return None

    except Exception as e:
        logger.error(f"Error deleting building: {e}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error deleting building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error deleting building: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{building_id}/jobs/{job_id}",
    response_model=None,
)
def add_job_to_building(
    building_id: str,
    job_id: str,
    user=Depends(require_job_access("job_id", [JobUserType.JOB_PJC])),
    db: Session = Depends(get_db),
):
    """Add a job to a building."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        success = building_service.add_job_to_building(building_id, job_id)
        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="RELATION_404",
                    messages=[MessageDto(message="Building or job not found")]
                ).dict(),
            )

        return None

    except Exception as e:
        logger.error(f"Error adding job to building: {e}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        RecursionError, ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error adding job to building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error adding job to building: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{building_id}/jobs/{job_id}",
    response_model=None,
)
def remove_job_from_building(
    building_id: str,
    job_id: str,
    user=Depends(require_job_access("job_id", [JobUserType.JOB_PJC])),
    db: Session = Depends(get_db),
):
    """Remove a job from a building."""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        success = building_service.remove_job_from_building(building_id, job_id)
        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="RELATION_404",
                    messages=[MessageDto(message="Building-job relation not found")]
                ).dict(),
            )

        return None

    except Exception as e:
        logger.error(f"Error removing job from building: {e}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        RecursionError, ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error removing job from building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error removing job from building: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{building_id}/soft-delete",
    response_model=None,
)
def soft_delete_building(
    building_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    db: Session = Depends(get_db),
):
    """Soft delete a building by setting deleted_at.
    Automatically cascades to related drawings through jobs.
    """
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        building_service = ApplicationBuildingServiceImpl(db_session=db)
        success = building_service.soft_delete_building(building_id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="BUILDING_404",
                    messages=[MessageDto(message=f"Building with ID {building_id} not found")]
                ).dict(),
            )

        return None

    except Exception as e:
        logger.error(f"Error soft deleting building: {e}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="BUILDING_ERROR",
                    messages=[MessageDto(message=f"Error soft deleting building: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="BUILDING_ERROR",
                messages=[MessageDto(message=f"Error soft deleting building: {str(e)}")]
            ).dict(),
        )
