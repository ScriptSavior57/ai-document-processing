import logging
from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.equipment_figure_dtos import (
    EquipmentTableFigureCreateRequestDto,
    EquipmentTableFigureExpandResponseDto,
    EquipmentTableFigureFilterDto,
    EquipmentTableFigurePaginationResponseDto,
    EquipmentTableFigureResponseDto,
    EquipmentTableFigureUpdateRequestDto,
)
from app.application.services.equipment_figure_service_impl import (
    ApplicationEquipmentFigureServiceImpl,
)
from app.core.dependencies import get_equipment_figure_service
from app.shared.types.enums import UserRole

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

router = APIRouter(tags=["Equipment Figure Relations"])


@router.get(
    "",
    response_model=EquipmentTableFigurePaginationResponseDto,
)
def get_equipment_figures(
    page: int = Query(1, ge=1, description="Page number"),
    countPerPage: int = Query(1000, ge=1, le=1000, description="Page size"),
    equipmentId: Optional[str] = Query(None, description="Filter by equipment ID"),
    tableFigureId: Optional[str] = Query(None, description="Filter by table figure ID"),
    expand: bool = Query(False, description="Whether to include related entities"),
    fetchAll: bool = Query(False, description="Fetch all data without pagination"),
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentFigureServiceImpl = Depends(get_equipment_figure_service),
):
    """
    Get all equipment-figure relations with pagination and optional filtering by equipment ID or table figure ID.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        # Create filter DTO if any filters are provided
        filter_dto = None
        if equipmentId or tableFigureId:
            filter_dto = EquipmentTableFigureFilterDto(
                equipmentId=equipmentId,
                tableFigureId=tableFigureId,
            )

        # Get equipment-figure relations with pagination
        result = service.get_equipment_figure_relations(page, countPerPage, filter_dto, expand, fetchAll)

        return result
    except ValueError as e:
        logger.error(f"Error retrieving equipment-figure relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment-figure relations: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving equipment-figure relations: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment-figure relations: {str(e)}"
                )]
            ).dict(),
        )


@router.get(
    "/{relation_id}",
    response_model=EquipmentTableFigureExpandResponseDto,
    deprecated=True
)
def get_equipment_figure(
    relation_id: str,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentFigureServiceImpl = Depends(get_equipment_figure_service),
):
    """
    Get a specific equipment-figure relation by ID.

    DEPRECATED: Use the list endpoint with filters instead.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        relation = service.get_equipment_figure_by_id(relation_id)
        return relation
    except ValueError as e:
        logger.error(f"Error retrieving equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error retrieving equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error retrieving equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )


@router.post(
    "",
    response_model=EquipmentTableFigureResponseDto,
    status_code=status.HTTP_201_CREATED,
)
def create_equipment_figure(
    request: EquipmentTableFigureCreateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentFigureServiceImpl = Depends(get_equipment_figure_service),
):
    """
    Create a new equipment-figure relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        created_relation = service.create_equipment_figure(request)
        return created_relation
    except ValueError as e:
        logger.error(f"Error creating equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error creating equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error creating equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error creating equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )


@router.patch(
    "/{relation_id}",
    response_model=EquipmentTableFigureResponseDto,
)
def update_equipment_figure(
    relation_id: str,
    request: EquipmentTableFigureUpdateRequestDto,
    user=Depends(require_roles(UserRole.ADMINISTRATOR, UserRole.MANAGER, UserRole.EDITOR)),
    service: ApplicationEquipmentFigureServiceImpl = Depends(get_equipment_figure_service),
):
    """
    Update an existing equipment-figure relation.

    Requires EDITOR or MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        updated_relation = service.update_equipment_figure(relation_id, request)
        return updated_relation
    except ValueError as e:
        logger.error(f"Error updating equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error updating equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error updating equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error updating equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )


@router.delete(
    "/{relation_id}",
    response_model=None,
)
def delete_equipment_figure(
    relation_id: str,
    user=Depends(require_roles(UserRole.MANAGER)),
    service: ApplicationEquipmentFigureServiceImpl = Depends(get_equipment_figure_service),
):
    """
    Delete a equipment-figure relation.

    Requires MANAGER role.
    """
    # If user is a JSONResponse instance, it means authentication failed
    if isinstance(user, JSONResponse):
        return user

    try:
        service.delete_equipment_figure(relation_id)
        return None
    except ValueError as e:
        logger.error(f"Error deleting equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )
    except Exception as e:
        logger.error(f"Error deleting equipment-figure relation: {str(e)}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="RELATION_ERROR",
                messages=[MessageDto(
                    message=f"Error deleting equipment-figure relation: {str(e)}"
                )]
            ).dict(),
        )
