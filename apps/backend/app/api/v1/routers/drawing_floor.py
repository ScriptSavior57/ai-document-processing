import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.drawing_floor_dtos import (
    DrawingFloorCreateRequestDto,
    DrawingFloorExpandResponseDto,
    DrawingFloorFilterDto,
    DrawingFloorPaginationResponseDto,
    DrawingFloorResponseDto,
    DrawingFloorUpdateRequestDto,
)
from app.application.services.drawing_floor_service_impl import DrawingFloorService
from app.core.dependencies import get_drawing_floor_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Drawing Floor Relations"])


@router.get(
    "",
    response_model=DrawingFloorPaginationResponseDto,
)
def get_drawing_floors(
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=1000, description="Page size"),
    drawingId: Optional[str] = Query(None, description="Filter by drawing ID"),
    floorId: Optional[str] = Query(None, description="Filter by floor ID"),
    expand: bool = Query(False, description="Whether to include related entities"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFloorService = Depends(get_drawing_floor_service),
):
    """
    Get all drawing-floor relations with pagination and optional filtering by drawing ID or floor ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if drawingId or floorId or expand:
            filter_dto = DrawingFloorFilterDto(
                drawingId=drawingId,
                floorId=floorId,
                expand=expand,
            )

        # Get drawing-floor relations with pagination
        result = service.get_drawing_floors(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except Exception as e:
        logger.error(f"Error retrieving drawing-floor relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving drawing-floor relations: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=DrawingFloorExpandResponseDto,
    deprecated=True
)
def get_drawing_floor(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFloorService = Depends(get_drawing_floor_service),
):
    """
    Get a specific drawing-floor relation by ID.

    DEPRECATED: Use the list endpoint with filters instead.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.get_drawing_floor_by_id(relation_id)

        return relation
    except HTTPException as e:
        logger.error(f"Error retrieving drawing-floor relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving drawing-floor relation: {str(e.detail)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving drawing-floor relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving drawing-floor relation: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=DrawingFloorResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_drawing_floor(
    request: DrawingFloorCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFloorService = Depends(get_drawing_floor_service),
):
    """
    Create a new drawing-floor relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.create_drawing_floor(request)

        return created_relation
    except HTTPException as e:
        logger.error(f"Error creating drawing-floor relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error creating drawing-floor relation: {str(e.detail)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating drawing-floor relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error creating drawing-floor relation: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=DrawingFloorResponseDto,
)
def update_drawing_floor(
    relation_id: str,
    request: DrawingFloorUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingFloorService = Depends(get_drawing_floor_service),
):
    """
    Update an existing drawing-floor relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        updated_relation = service.update_drawing_floor(relation_id, request)

        return updated_relation
    except HTTPException as e:
        logger.error(f"Error updating drawing-floor relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error updating drawing-floor relation: {str(e.detail)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating drawing-floor relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error updating drawing-floor relation: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    response_model=None,
)
def delete_drawing_floor(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: DrawingFloorService = Depends(get_drawing_floor_service),
):
    """
    Delete a drawing-floor relation.

    Requires MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.delete_drawing_floor(relation_id)

        return None
    except HTTPException as e:
        logger.error(f"Error deleting drawing-floor relation: {str(e.detail)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting drawing-floor relation: {str(e.detail)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting drawing-floor relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting drawing-floor relation: {str(e)}"
                )]
            ).dict(),
        )
