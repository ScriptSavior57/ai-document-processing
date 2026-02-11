import logging
from typing import Any, Dict, Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import (
    require_job_access,
    require_roles,
)
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.drawing_dtos import (
    ApplicationDrawingCreateRequestDto,
    ApplicationDrawingExportResponseDto,
    ApplicationDrawingPaginatedResponseDto,
    ApplicationDrawingResponseDto,
    ApplicationDrawingUpdateRequestDto,
    ApplicationDrawingWithContextResponseDto,
)
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.core.dependencies import getDrawingService
from app.shared.types.enums import DrawingTypeEnum, UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Drawings"])


@router.get(
    "",
    response_model=ApplicationDrawingPaginatedResponseDto,
    summary="Get all drawings with pagination",
    description="Returns a paginated list of drawings. Requires MANAGER or EDITOR role.",
)
def getDrawings(
    jobId: str = Query(..., description="Filter by job ID (required)"),
    search: Optional[str] = Query(None, description="Search by drawing name"),
    page: int = Query(1, ge=1, description="Page number, starting from 1"),
    countPerPage: int = Query(1000, ge=1, le=5000, description="Number of items per page"),
    type: Optional[DrawingTypeEnum] = Query(None, description="Filter by drawing type"),
    deleted: bool = Query(False, description="Include soft-deleted drawings"),
    expand: bool = Query(False, description="Legacy parameter - ignored"),
    user=Depends(require_job_access("jobId")),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Get all drawings with pagination"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Prepare filters
        filters: Dict[str, Any] = {
            "jobId": jobId,
            "deleted": deleted,
            "expand": expand
        }
        if search:
            filters["search"] = search
        if type:
            filters["type"] = type

        # Get drawings with pagination
        drawings, total = drawingService.getAllDrawings(page, countPerPage, filters)

        # Calculate total pages
        totalPages = (total + countPerPage - 1) // countPerPage if countPerPage > 0 else 0

        return ApplicationDrawingPaginatedResponseDto(
            items=drawings,
            meta={
                "page": page,
                "countPerPage": countPerPage,
                "totalPages": totalPages,
                "totalCount": total
            }
        )

    except Exception as e:
        logger.error(f"Error retrieving drawings: {str(e)}", exc_info=True)
        # Handle more error types with appropriate error codes
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                       IndexError, NameError, UnboundLocalError, RuntimeError,
                       AssertionError, ModuleNotFoundError, ImportError, OSError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_ERROR",
                    messages=[MessageDto(message=f"Error retrieving drawings: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawings: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/export",
    response_model=ApplicationDrawingExportResponseDto,
    summary="Export all drawings for a job",
    description="Export all drawings data for a specific job. Requires appropriate role access.",
)
def export_drawings(
    jobId: str = Query(..., description="Job ID to export drawings for"),
    user=Depends(require_job_access("jobId")),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Export all drawings for a specific job"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        # Export drawings using the application service
        result = drawingService.exportDrawingsByJobId(jobId)
        return result

    except ValueError as e:
        logger.error(f"Error exporting drawings for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="JOB_404",
                messages=[MessageDto(message=f"Job with ID {jobId} not found or no drawings available")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error exporting drawings for job {jobId}: {str(e)}", exc_info=True)
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_EXPORT_ERROR",
                messages=[MessageDto(message=f"Error exporting drawings: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{drawingId}",
    response_model=ApplicationDrawingWithContextResponseDto,
    summary="Get drawing by ID with context",
    description="Returns a drawing with context (previous/next drawings). Requires MANAGER or EDITOR role.",
)
def getDrawing(
    drawingId: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Get a drawing by ID with context"""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        drawing = drawingService.getDrawingByIdExpanded(drawingId)

        if not drawing:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="DRAWING_404",
                    messages=[MessageDto(message=f"Drawing with ID {drawingId} not found")]
                ).dict(),
            )

        return drawing

    except Exception as e:
        logger.error(f"Error retrieving drawing: {str(e)}", exc_info=True)
        # Handle different error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_ERROR",
                    messages=[MessageDto(message=f"Error retrieving drawing: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationDrawingResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new drawing",
    description="Creates a new drawing. Requires MANAGER role.",
)
def createDrawing(
    request: ApplicationDrawingCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Create a new drawing"""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create drawing
        createdDrawing = drawingService.createDrawing(request)

        return createdDrawing
    except Exception as e:
        logger.error(f"Error creating drawing: {str(e)}", exc_info=True)
        # Handle all the specified error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError,
                        IndexError, NameError, UnboundLocalError, ImportError,
                        ModuleNotFoundError, RuntimeError, RecursionError,
                        ArithmeticError, ZeroDivisionError, OverflowError,
                        FloatingPointError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="CREATE_ERROR",
                    messages=[MessageDto(message=f"Error creating drawing: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error creating drawing: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{drawingId}",
    response_model=ApplicationDrawingResponseDto,
    summary="Update a drawing",
    description="Updates an existing drawing. Requires MANAGER role.",
)
def updateDrawing(
    drawingId: str,
    request: ApplicationDrawingUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Partially update a drawing"""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Update drawing
        updatedDrawing = drawingService.updateDrawing(drawingId, request)

        if not updatedDrawing:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="DRAWING_404",
                    messages=[MessageDto(message=f"Drawing with ID {drawingId} not found")]
                ).dict(),
            )

        return updatedDrawing

    except Exception as e:
        logger.error(f"Error updating drawing: {str(e)}", exc_info=True)
        # Handle error types
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, RecursionError,
                        ArithmeticError, AssertionError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_ERROR",
                    messages=[MessageDto(message=f"Error updating drawing: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error updating drawing: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/{drawingId}/soft-delete",
    response_model=None,
    summary="Soft delete a drawing",
    description="Soft deletes a drawing by setting deleted_at. Requires MANAGER role.",
)
def softDeleteDrawing(
    drawingId: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Soft delete a drawing by setting deleted_at"""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Soft delete drawing
        success = drawingService.softDeleteDrawing(drawingId)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="DRAWING_404",
                    messages=[MessageDto(message=f"Drawing with ID {drawingId} not found")]
                ).dict(),
            )

        # Return success message
        return None
    except Exception as e:
        logger.error(f"Error soft deleting drawing: {str(e)}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_ERROR",
                    messages=[MessageDto(message=f"Error soft deleting drawing: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error soft deleting drawing: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{drawingId}",
    response_model=None,
    status_code=status.HTTP_200_OK,
    summary="Delete a drawing",
    description="Hard deletes a drawing. Must be soft-deleted first. Requires MANAGER role.",
)
def deleteDrawing(
    drawingId: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER)),
    drawingService: DrawingApplicationService = Depends(getDrawingService),
):
    """Delete a drawing by ID (hard delete) - must be soft-deleted first"""
    # Check if user is an JSONResponse instance (authentication error)
    if isinstance(user, JSONResponse):
        return user

    try:
        # Check if drawing is soft-deleted first
        isSoftDeleted = drawingService.isDrawingSoftDeleted(drawingId)

        if not isSoftDeleted:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_NOT_SOFT_DELETED",
                    messages=[MessageDto(message=f"Drawing with ID {drawingId} must be soft-deleted before hard deletion")]
                ).dict(),
            )

        # Delete drawing
        success = drawingService.deleteDrawing(drawingId)

        if not success:
            return JSONResponse(
                status_code=status.HTTP_404_NOT_FOUND,
                content=ErrorResponseDto(
                    code="DRAWING_404",
                    messages=[MessageDto(message=f"Drawing with ID {drawingId} not found")]
                ).dict(),
            )

        # Return success message
        return None
    except Exception as e:
        logger.error(f"Error deleting drawing: {str(e)}", exc_info=True)
        # Handle a wider range of errors
        if isinstance(e, (ValueError, TypeError, KeyError, AttributeError, IndexError,
                        NameError, UnboundLocalError, RuntimeError, OSError, FileNotFoundError,
                        PermissionError, IsADirectoryError, IOError)):
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=ErrorResponseDto(
                    code="DRAWING_ERROR",
                    messages=[MessageDto(message=f"Error deleting drawing: {str(e)}")]
                ).dict(),
            )

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing: {str(e)}")]
            ).dict(),
        )
