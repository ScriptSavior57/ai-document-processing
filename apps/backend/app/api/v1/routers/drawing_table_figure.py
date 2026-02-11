import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.drawing_table_figure_dtos import (
    DrawingTableFigureCreateRequestDto,
    DrawingTableFigureExpandPaginationResponseDto,
    DrawingTableFigureExpandResponseDto,
    DrawingTableFigureFilterDto,
    DrawingTableFigureResponseDto,
    DrawingTableFigureUpdateRequestDto,
)
from app.application.services.drawing_figure_service_impl import (
    DrawingFigureServiceImpl,
)
from app.core.dependencies import get_drawing_figure_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Drawing Figure Relations"])


@router.get(
    "",
    response_model=DrawingTableFigureExpandPaginationResponseDto,
)
def get_drawing_figures(
    drawingId: Optional[str] = Query(None, description="Filter by drawing ID"),
    tableFigureId: Optional[str] = Query(None, description="Filter by table figure ID"),
    tableFigureName: Optional[str] = Query(None, description="Filter by table figure name (partial match)"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=10000, description="Number of items per page"),
    expand: bool = Query(False, description="Whether to expand drawing and figure details"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFigureServiceImpl = Depends(get_drawing_figure_service),
):
    """
    Get all drawing-figure relations with pagination and optional filtering by drawing ID, table figure ID, or table figure name.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if drawingId or tableFigureId or tableFigureName:
            filter_dto = DrawingTableFigureFilterDto(
                drawingId=drawingId,
                tableFigureId=tableFigureId,
                tableFigureName=tableFigureName,
            )

        # Get drawing-figure relations with pagination
        result = service.get_drawing_figures(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except Exception as e:
        logger.error(f"Error retrieving drawing-figure relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-figure relations: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=DrawingTableFigureExpandResponseDto,
)
def get_drawing_figure(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFigureServiceImpl = Depends(get_drawing_figure_service),
):
    """
    Get a specific drawing-figure relation by ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.get_drawing_figure_by_id(relation_id)

        return relation
    except HTTPException as e:
        logger.error(f"Error retrieving drawing-figure relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-figure relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving drawing-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-figure relation: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=DrawingTableFigureResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_drawing_figure(
    request: DrawingTableFigureCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFigureServiceImpl = Depends(get_drawing_figure_service),
):
    """
    Create a new drawing-figure relation with bounding box data and thumbnail image path.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSON, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.create_drawing_figure(request)

        return created_relation
    except HTTPException as e:
        logger.error(f"Error creating drawing-figure relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error creating drawing-figure relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating drawing-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error creating drawing-figure relation: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=DrawingTableFigureResponseDto,
)
def update_drawing_figure(
    relation_id: str,
    request: DrawingTableFigureUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFigureServiceImpl = Depends(get_drawing_figure_service),
):
    """
    Update an existing drawing-figure relation, including bounding box data and thumbnail image.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        updated_relation = service.update_drawing_figure(relation_id, request)

        return updated_relation
    except HTTPException as e:
        logger.error(f"Error updating drawing-figure relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error updating drawing-figure relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating drawing-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error updating drawing-figure relation: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    response_model=None,
)
def delete_drawing_figure(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: DrawingFigureServiceImpl = Depends(get_drawing_figure_service),
):
    """
    Soft delete a drawing-figure relation.

    This sets the deleted_at timestamp instead of removing the record from the database.

    Requires MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.delete_drawing_figure(relation_id)

        return None
    except HTTPException as e:
        logger.error(f"Error deleting drawing-figure relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing-figure relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting drawing-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing-figure relation: {str(e)}")]
            ).dict(),
        )
