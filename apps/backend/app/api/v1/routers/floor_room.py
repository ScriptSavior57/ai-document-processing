import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.floor_room_dtos import (
    FloorRoomCreateRequestDto,
    FloorRoomExpandPaginationResponseDto,
    FloorRoomExpandResponseDto,
    FloorRoomFilterDto,
    FloorRoomResponseDto,
    FloorRoomUpdateRequestDto,
)
from app.application.services.floor_room_service_impl import FloorRoomService
from app.core.dependencies import get_floor_room_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Floor Room Relations"])


@router.get(
    "",
    response_model=FloorRoomExpandPaginationResponseDto,
)
def get_floor_rooms(
    floorId: Optional[str] = Query(None, description="Filter by floor ID"),
    roomId: Optional[str] = Query(None, description="Filter by room ID"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=10000, description="Number of items per page"),
    expand: bool = Query(False, description="Whether to expand floor and room details"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: FloorRoomService = Depends(get_floor_room_service),
):
    """
    Get all floor-room relations with pagination and optional filtering by floor ID or room ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if floorId or roomId:
            filter_dto = FloorRoomFilterDto(
                floorId=floorId,
                roomId=roomId,
            )

        # Get floor-room relations with pagination
        result = service.get_floor_rooms(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except Exception as e:
        logger.error(f"Error retrieving floor-room relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving floor-room relations: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=FloorRoomExpandResponseDto,
)
def get_floor_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: FloorRoomService = Depends(get_floor_room_service),
):
    """
    Get a specific floor-room relation by ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.get_floor_room_by_id(relation_id)

        return relation
    except HTTPException as e:
        logger.error(f"Error retrieving floor-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="RELATION_404" if e.status_code == 404 else "RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving floor-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving floor-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving floor-room relation: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=FloorRoomResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_floor_room(
    request: FloorRoomCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: FloorRoomService = Depends(get_floor_room_service),
):
    """
    Create a new floor-room relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.create_floor_room(request)

        return created_relation
    except HTTPException as e:
        logger.error(f"Error creating floor-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="CREATE_ERROR",
                messages=[MessageDto(message=f"Error creating floor-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating floor-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="CREATE_ERROR",
                messages=[MessageDto(message=f"Error creating floor-room relation: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=FloorRoomResponseDto,
)
def update_floor_room(
    relation_id: str,
    request: FloorRoomUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: FloorRoomService = Depends(get_floor_room_service),
):
    """
    Update an existing floor-room relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        updated_relation = service.update_floor_room(relation_id, request)

        return updated_relation
    except HTTPException as e:
        logger.error(f"Error updating floor-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="UPDATE_ERROR",
                messages=[MessageDto(message=f"Error updating floor-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating floor-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="UPDATE_ERROR",
                messages=[MessageDto(message=f"Error updating floor-room relation: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    status_code=status.HTTP_200_OK,
)
def delete_floor_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: FloorRoomService = Depends(get_floor_room_service),
):
    """
    Delete a floor-room relation.

    Requires MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.delete_floor_room(relation_id)

        return JSONResponse(
            status_code=status.HTTP_200_OK,
            content={"message": "Floor-room relation deleted successfully"},
        )
    except HTTPException as e:
        logger.error(f"Error deleting floor-room relation: {str(e.detail)}")
        return JSONResponse(
            status_code=e.status_code,
            content=ErrorResponseDto(
                code="DELETE_ERROR",
                messages=[MessageDto(message=f"Error deleting floor-room relation: {str(e.detail)}")]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting floor-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DELETE_ERROR",
                messages=[MessageDto(message=f"Error deleting floor-room relation: {str(e)}")]
            ).dict(),
        )
