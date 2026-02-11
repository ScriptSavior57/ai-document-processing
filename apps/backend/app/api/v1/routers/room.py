import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_job_access, require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.room_dtos import (
    ApplicationRoomCreateRequestDto,
    ApplicationRoomExpandResponseDto,
    ApplicationRoomExportResponseDto,
    ApplicationRoomFilterDto,
    ApplicationRoomListRequestDto,
    ApplicationRoomPaginatedResponseDto,
    ApplicationRoomUpdateRequestDto,
)
from app.application.services.room_service_impl import ApplicationRoomServiceImpl
from app.core.dependencies import getRoomService
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Rooms"],
)


@router.get(
    "",
    response_model=ApplicationRoomPaginatedResponseDto,
    summary="Get all rooms with pagination",
    description="Returns a paginated list of rooms. Requires MANAGER role.",
)
def get_rooms(
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(
        1000, ge=1, le=5000, description="Number of items per page"
    ),
    search: Optional[str] = Query(
        None, description="Search rooms by name"
    ),
    jobId: str = Query(
        ..., description="Filter rooms by job ID (required)"
    ),
    floorId: Optional[str] = Query(
        None, description="Filter rooms by floor ID"
    ),
    deleted: bool = Query(False, description="Include deleted rooms"),
    expand: bool = Query(False, description="Expand relationships"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """
    Get paginated rooms with optional filtering.

    Requires EDITOR or MANAGER role.
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Add filters if any provided
        filter_params = None
        if any([search, jobId, floorId, deleted, expand]):
            filter_params = ApplicationRoomFilterDto(
                search=search,
                jobId=jobId,
                # floorId=floorId,
                deleted=deleted,
                expand=expand,
            )

        # Create the complete request
        request = ApplicationRoomListRequestDto(
            page=page,
            countPerPage=countPerPage,
            filter=filter_params,
        )

        # Get paginated rooms using injected service
        result = room_service.get_rooms_paginated(request)

        # Return data directly
        return result
    except Exception as e:
        logger.error(f"Error retrieving rooms: {e}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                    IndexError, NameError, UnboundLocalError, RuntimeError,
                    AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving rooms: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving rooms: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/export",
    response_model=ApplicationRoomExportResponseDto,
    summary="Export all rooms for a job",
    description="Export all rooms data for a specific job. Requires appropriate role access.",
)
def export_rooms(
    jobId: str = Query(..., description="Job ID to export rooms for"),
    user=Depends(require_job_access("jobId")),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Export all rooms for a specific job"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Export rooms using the application service
        result = room_service.export_rooms_by_job_id(jobId)
        return result

    except ValueError as e:
        logger.error(f"Error exporting rooms for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="JOB_404",
                messages=[MessageDto(message=f"Job with ID {jobId} not found or no rooms available")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error exporting rooms for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_EXPORT_ERROR",
                messages=[MessageDto(message=f"Error exporting rooms: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{id}",
    response_model=ApplicationRoomExpandResponseDto,
    summary="Get room by ID",
    description="Returns a room with expanded data. Requires MANAGER role.",
)
def get_room(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER, UserRole.EDITOR)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Get a room by ID."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        room = room_service.get_room(id)
        if not room:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="ROOM_404",
                    messages=[MessageDto(
                        message="Room not found"
                    )]
                ).dict(),
            )

        # Return data directly
        return room
    except Exception as e:
        logger.error(f"Error retrieving room: {e}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error retrieving room: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving room: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationRoomExpandResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new room",
    description="Creates a new room. Requires EDITOR or MANAGER role.",
)
def create_room(
    payload: ApplicationRoomCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Create a new room."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        room = room_service.create_room(payload)

        # Return data directly
        return room
    except Exception as e:
        logger.error(f"Error creating room: {e}", exc_info=True)
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, ImportError,
                       ModuleNotFoundError, RuntimeError, RecursionError,
                       ArithmeticError, ZeroDivisionError, OverflowError,
                       FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error creating room: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error creating room: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{id}",
    response_model=ApplicationRoomExpandResponseDto,
    summary="Update a room",
    description="Updates an existing room. Requires EDITOR or MANAGER role.",
)
def update_room(
    id: str,
    payload: ApplicationRoomUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Update an existing room."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        room = room_service.update_room(id, payload)

        if not room:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="ROOM_404",
                    messages=[MessageDto(
                        message=f"Room with ID {id} not found"
                    )]
                ).dict(),
            )

        # Return data directly
        return room
    except Exception as e:
        logger.error(f"Error updating room: {e}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, RuntimeError,
                        RecursionError, ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error updating room: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error updating room: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{id}",
    status_code=status.HTTP_200_OK,
    summary="Delete a room",
    description="Performs a soft delete on a room. Requires MANAGER role.",
)
def delete_room(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Delete a room by ID."""
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        success = room_service.delete_room(id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="ROOM_404",
                    messages=[MessageDto(
                        message=f"Room with ID {id} not found"
                    )]
                ).dict(),
            )

        # Return None for successful delete
        return None
    except Exception as e:
        logger.error(f"Error deleting room: {e}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error deleting room: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting room: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "/{id}/soft-delete",
    status_code=status.HTTP_200_OK,
    summary="Soft delete a room",
    description="Soft deletes a room by setting its deleted_at timestamp. Requires MANAGER role.",
)
def soft_delete_room(
    id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    room_service: ApplicationRoomServiceImpl = Depends(getRoomService),
):
    """Soft delete a room by setting deleted_at.

    This endpoint explicitly performs a soft delete operation
    (sets the deleted_at timestamp instead of removing the record).
    """
    # Check if user is a JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Use injected service
        success = room_service.soft_delete_room(id)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="ROOM_404",
                    messages=[MessageDto(
                        message=f"Room with ID {id} not found"
                    )]
                ).dict(),
            )

        # Return None for successful delete
        return None
    except ValueError as e:
        error_message = str(e).lower()
        logger.warning(f"Room soft deletion failed: {error_message}")

        # Check if error is related to foreign key constraint or relationship
        if "foreign key" in error_message or "constraint" in error_message or "associated" in error_message or "relationship" in error_message:
            return JSONResponse(
                status_code=status.HTTP_409_CONFLICT,
                content=ErrorResponseDto(
                    code="CONSTRAINT_ERROR",
                    messages=[MessageDto(
                        message=f"Cannot soft delete room: {str(e)}"
                    )]
                ).dict(),
            )
        else:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting room: {str(e)}"
                    )]
                ).dict(),
            )
    except Exception as e:
        logger.error(f"Error soft deleting room: {e}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (TypeError, KeyError, AttributeError, IndexError, NameError,
                        UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="ROOM_ERROR",
                    messages=[MessageDto(
                        message=f"Error soft deleting room: {str(e)}"
                    )]
                ).dict(),
            )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="ROOM_ERROR",
                messages=[MessageDto(
                    message=f"Error soft deleting room: {str(e)}"
                )]
            ).dict(),
        )
