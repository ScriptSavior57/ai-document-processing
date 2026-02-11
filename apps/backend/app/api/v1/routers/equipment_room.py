import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
)
from app.application.dtos.equipment_room_dtos import (
    ApplicationEquipmentRoomCreateRequestDto,
    ApplicationEquipmentRoomExpandedPaginationResponseDto,
    ApplicationEquipmentRoomExpandResponseDto,
    ApplicationEquipmentRoomFilterDto,
    ApplicationEquipmentRoomResponseDto,
    ApplicationEquipmentRoomUpdateRequestDto,
)
from app.application.services.equipment_room_service_impl import (
    ApplicationEquipmentRoomServiceImpl,
)
from app.core.dependencies import get_equipment_room_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Equipment Room Relations"])


@router.get(
    "",
    response_model=ApplicationEquipmentRoomExpandedPaginationResponseDto,
)
def get_equipment_rooms(
    equipmentId: Optional[str] = Query(None, description="Filter by equipment ID"),
    roomId: Optional[str] = Query(None, description="Filter by room ID"),
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=1000, description="Number of items per page"),
    expand: bool = Query(False, description="Whether to expand equipment and room details"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentRoomServiceImpl = Depends(get_equipment_room_service),
):
    """
    Get all equipment-room relations with pagination and optional filtering by equipment ID or room ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if equipmentId or roomId:
            filter_dto = ApplicationEquipmentRoomFilterDto(
                equipmentId=equipmentId,
                roomId=roomId,
            )

        # Get equipment-room relations with pagination using camelCase method names
        result = service.getEquipmentRooms(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except Exception as e:
        logger.error(f"Error retrieving equipment-room relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving equipment-room relations: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=ApplicationEquipmentRoomExpandResponseDto,
)
def get_equipment_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentRoomServiceImpl = Depends(get_equipment_room_service),
):
    """
    Get a specific equipment-room relation by ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.getEquipmentRoomById(relation_id)

        return relation
    except ValueError as e:
        logger.error(f"Equipment-room relation not found: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="RELATION_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error retrieving equipment-room relation: {str(e)}")]
            ).dict(),
        )


@router.post(
    "",
    response_model=ApplicationEquipmentRoomResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment_room(
    request: ApplicationEquipmentRoomCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentRoomServiceImpl = Depends(get_equipment_room_service),
):
    """
    Create a new equipment-room relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSON, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.createEquipmentRoom(request)

        return created_relation
    except ValueError as e:
        logger.error(f"Validation error creating equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="VALIDATION_ERROR",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error creating equipment-room relation: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=ApplicationEquipmentRoomResponseDto,
)
def update_equipment_room(
    relation_id: str,
    request: ApplicationEquipmentRoomUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentRoomServiceImpl = Depends(get_equipment_room_service),
):
    """
    Update an existing equipment-room relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        updated_relation = service.updateEquipmentRoom(relation_id, request)

        return updated_relation
    except ValueError as e:
        logger.error(f"Validation error updating equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="VALIDATION_ERROR",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error updating equipment-room relation: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    response_model=None,
)
def delete_equipment_room(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationEquipmentRoomServiceImpl = Depends(get_equipment_room_service),
):
    """
    Delete a equipment-room relation.

    This permanently removes the record from the database.

    Requires MANAGER role.
    """
    # If user is an JSONResponse, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.deleteEquipmentRoom(relation_id)

        return None
    except ValueError as e:
        logger.error(f"Equipment-room relation not found for deletion: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="RELATION_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting equipment-room relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(message=f"Error deleting equipment-room relation: {str(e)}")]
            ).dict(),
        )
