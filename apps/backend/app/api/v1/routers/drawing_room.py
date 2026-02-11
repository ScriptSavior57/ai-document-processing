import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import (
    ApplicationPaginationResponseDto,
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.drawing_room_dtos import (
    DrawingRoomCreateRequestDto,
    DrawingRoomExpandResponseDto,
    DrawingRoomFilterDto,
    DrawingRoomResponseDto,
    DrawingRoomUpdateRequestDto,
)
from app.application.services.drawing_room_service_impl import DrawingRoomService
from app.core.dependencies import get_drawing_room_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Drawing Room Relations"])


@router.get(
    "",
    response_model=ApplicationPaginationResponseDto[DrawingRoomExpandResponseDto],
)
def get_drawing_rooms(
    drawingId: Optional[str] = Query(None, description="Filter by drawing ID"),
    roomId: Optional[str] = Query(None, description="Filter by room ID"),
    roomName: Optional[str] = Query(None, description="Filter by room name (partial match)"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=10000, description="Number of items per page"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    expand: bool = Query(False, description="Whether to expand drawing and room details"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingRoomService = Depends(get_drawing_room_service),
):
    """
    Get all drawing-room relations with pagination and optional filtering by drawing ID, room ID, or room name.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if drawingId or roomId or roomName:
            filter_dto = DrawingRoomFilterDto(
                drawingId=drawingId,
                roomId=roomId,
                roomName=roomName,
            )

        # Get drawing-room relations with pagination
        result = service.get_drawing_rooms(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except Exception as e:
        logger.error(f"Error retrieving drawing-room relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-room relations: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=DrawingRoomExpandResponseDto,
)
def get_drawing_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingRoomService = Depends(get_drawing_room_service),
):
    """
    Get a specific drawing-room relation by ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.get_drawing_room_by_id(relation_id)

        return relation
    except HTTPException as e:
        logger.error(f"Error retrieving drawing-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="RELATION_404" if e.status_code == 404 else "RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving drawing-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving drawing-room relation: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=DrawingRoomResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_drawing_room(
    request: DrawingRoomCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingRoomService = Depends(get_drawing_room_service),
):
    """
    Create a new drawing-room relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.create_drawing_room(request)

        return created_relation
    except HTTPException as e:
        logger.error(f"Error creating drawing-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="CREATE_ERROR",
                messages=[MessageDto(message=f"Error creating drawing-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating drawing-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="CREATE_ERROR",
                messages=[MessageDto(message=f"Error creating drawing-room relation: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=DrawingRoomResponseDto,
)
def update_drawing_room(
    relation_id: str,
    request: DrawingRoomUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: DrawingRoomService = Depends(get_drawing_room_service),
):
    """
    Update an existing drawing-room relation.

    Requires EDITOR or MANAGER role.
    """
    logger.info(f"Updating drawing-room relation {relation_id} with request: {request}")
    logger.info(f"User: {user}")

    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        logger.error(f"Authentication failed for relation {relation_id}")
        return user

    try:
        updated_relation = service.update_drawing_room(relation_id, request)
        logger.info(f"Successfully updated drawing-room relation {relation_id}")
        return updated_relation
    except HTTPException as e:
        logger.error(f"Error updating drawing-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="UPDATE_ERROR",
                messages=[MessageDto(message=f"Error updating drawing-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating drawing-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="UPDATE_ERROR",
                messages=[MessageDto(message=f"Error updating drawing-room relation: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    status_code=status.HTTP_200_OK,
)
def delete_drawing_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: DrawingRoomService = Depends(get_drawing_room_service),
):
    """
    Delete a drawing-room relation.

    Requires MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.delete_drawing_room(relation_id)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Drawing-room relation deleted successfully"},
        )
    except HTTPException as e:
        logger.error(f"Error deleting drawing-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="DELETE_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting drawing-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DELETE_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing-room relation: {str(e)}")]
            ).dict(),
        )
