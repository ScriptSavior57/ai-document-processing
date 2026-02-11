import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status  # type: ignore
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import (
    ErrorResponseDto,
    MessageDto,
    SuccessResponseDto,
)
from app.application.dtos.drawing_equipment_dtos import (
    DrawingEquipmentCreateRequestDto,
    DrawingEquipmentPaginationResponseDto,
    DrawingEquipmentResponseDto,
    DrawingEquipmentUpdateRequestDto,
)
from app.application.services.drawing_equipment_service_impl import (
    DrawingEquipmentService,
)
from app.core.dependencies import get_drawing_equipment_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Drawing Equipment Relations"])


@router.get(
    "",
    response_model=DrawingEquipmentPaginationResponseDto,
    status_code=status.HTTP_200_OK,
    summary="Get Drawing Equipments",
    description="Get all drawing-equipment relations with pagination and optional filtering by drawing ID, equipment ID, or equipment name.",
)
def get_drawing_equipments(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    countPerPage: int = Query(10, ge=1, le=100, description="Number of items per page"),
    drawingId: Optional[str] = Query(None, description="Filter by drawing ID"),
    equipmentId: Optional[str] = Query(None, description="Filter by equipment ID"),
    equipmentName: Optional[str] = Query(None, description="Filter by equipment name (partial match)"),
    expand: bool = Query(False, description="Include expanded data"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    drawing_equipment_service: DrawingEquipmentService = Depends(get_drawing_equipment_service),
    current_user: dict = Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
):
    """Get paginated drawing-equipment relations with optional filtering."""
    try:
        result = drawing_equipment_service.get_drawing_equipments(
            page=page,
            count_per_page=countPerPage,
            drawing_id=drawingId,
            equipment_id=equipmentId,
            equipment_name=equipmentName,
            expand=expand,
            fetchAll=fetchAll,
        )
        return result
    except Exception as e:
        logger.error(f"Error getting drawing-equipment relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_equipment_GET_ERROR",
                messages=[MessageDto(message=f"Error getting drawing-equipment relations: {str(e)}")]
            ).dict(),
        )


@router.post(
    "/",
    response_model=DrawingEquipmentResponseDto,
    status_code=status.HTTP_201_CREATED,
    summary="Create Drawing Equipment",
    description="Create a new drawing-equipment relation.",
)
def create_drawing_equipment(
    request: DrawingEquipmentCreateRequestDto,
    drawing_equipment_service: DrawingEquipmentService = Depends(get_drawing_equipment_service),
    current_user: dict = Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
):
    """Create a new drawing-equipment relation."""
    try:
        result = drawing_equipment_service.create_drawing_equipment(request)
        return result
    except ValueError as e:
        logger.warning(f"Validation error creating drawing-equipment relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="DRAWING_equipment_VALIDATION_ERROR",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating drawing-equipment relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_equipment_CREATE_ERROR",
                messages=[MessageDto(message=f"Error creating drawing-equipment relation: {str(e)}")]
            ).dict(),
        )


@router.get(
    "/{id}",
    response_model=DrawingEquipmentResponseDto,
    status_code=status.HTTP_200_OK,
    summary="Get Drawing Equipment",
    description="Get a specific drawing-equipment relation by ID.",
)
def get_drawing_equipment(
    id: str,
    drawing_equipment_service: DrawingEquipmentService = Depends(get_drawing_equipment_service),
    current_user: dict = Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
):
    """Get a drawing-equipment relation by ID."""
    try:
        result = drawing_equipment_service.get_drawing_equipment_by_id(id)
        return result
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="DRAWING_equipment_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error getting drawing-equipment relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_equipment_GET_ERROR",
                messages=[MessageDto(message=f"Error getting drawing-equipment relation: {str(e)}")]
            ).dict(),
        )


@router.delete(
    "/{id}",
    response_model=SuccessResponseDto,
    status_code=status.HTTP_200_OK,
    summary="Delete Drawing Equipment",
    description="Delete a drawing-equipment relation.",
)
def delete_drawing_equipment(
    id: str,
    drawing_equipment_service: DrawingEquipmentService = Depends(get_drawing_equipment_service),
    current_user: dict = Depends(require_roles(UserRole.MANAGER)),
):
    """Delete a drawing-equipment relation by ID."""
    try:
        drawing_equipment_service.delete_drawing_equipment(id)
        return SuccessResponseDto(
            code="DRAWING_equipment_DELETED_SUCCESS",
            messages=[MessageDto(message=f"Drawing equipment relation with ID {id} has been successfully deleted")]
        )
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="DRAWING_equipment_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting drawing-equipment relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_equipment_DELETE_ERROR",
                messages=[MessageDto(message=f"Error deleting drawing-equipment relation: {str(e)}")]
            ).dict(),
        )


@router.patch(
    "/{id}",
    response_model=DrawingEquipmentResponseDto,
    status_code=status.HTTP_200_OK,
    summary="Update Drawing Equipment",
    description="Update an existing drawing-equipment relation.",
)
def update_drawing_equipment(
    id: str,
    request: DrawingEquipmentUpdateRequestDto,
    drawing_equipment_service: DrawingEquipmentService = Depends(get_drawing_equipment_service),
    current_user: dict = Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
):
    """Update a drawing-equipment relation by ID."""
    try:
        result = drawing_equipment_service.update_drawing_equipment(id, request)
        return result
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="DRAWING_equipment_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating drawing-equipment relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="DRAWING_equipment_UPDATE_ERROR",
                messages=[MessageDto(message=f"Error updating drawing-equipment relation: {str(e)}")]
            ).dict(),
        )
