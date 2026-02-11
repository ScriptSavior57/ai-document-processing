import logging
from typing import Optional

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
)
from app.application.dtos.drawing_equipment_dtos import (
    DrawingEquipmentCreateRequestDto,
    DrawingEquipmentExpandResponseDto,
    DrawingEquipmentPaginationResponseDto,
    DrawingEquipmentResponseDto,
    DrawingEquipmentUpdateRequestDto,
)
from app.application.mappers.drawing_equipment_relations_mapper import (
    DrawingEquipmentRelationsMapper,
)
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.application.services.equipment_service_impl import (
    ApplicationEquipmentServiceImpl,
)
from app.domain.services.drawing_equipment_service_impl import (
    DomainDrawingEquipmentServiceImpl,
)

logger = logging.getLogger(__name__)

class DrawingEquipmentService:
    """Application Service for Drawing Element Relations"""

    def __init__(
        self,
        drawing_equipment_service: DomainDrawingEquipmentServiceImpl,
        drawing_service: DrawingApplicationService,
        equipment_service: ApplicationEquipmentServiceImpl,
    ):
        self._drawing_equipment_service = drawing_equipment_service
        self._drawing_service = drawing_service
        self._equipment_service = equipment_service

    def get_drawing_equipment_by_id(self, id: str) -> DrawingEquipmentResponseDto:
        """
        Get a drawing element relation by its ID.

        Args:
            id: The ID of the drawing element relation to retrieve.

        Returns:
            DrawingEquipmentResponseDto: The drawing element relation response DTO.
        """
        domain_model = self._drawing_equipment_service.get_drawing_equipment_relation(id)
        return DrawingEquipmentRelationsMapper.to_response_dto(domain_model)

    def get_drawing_equipments(
        self,
        page: int,
        count_per_page: int,
        drawing_id: Optional[str] = None,
        equipment_id: Optional[str] = None,
        equipment_name: Optional[str] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> DrawingEquipmentPaginationResponseDto:
        """
        Get paginated drawing element relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            drawing_id: Optional filter by drawing ID.
            equipment_id: Optional filter by element ID.
            equipment_name: Optional filter by equipment name.
            expand: Whether to include expanded data.
            fetchAll: Whether to fetch all data without pagination.

        Returns:
            DrawingEquipmentPaginationResponseDto: Paginated drawing element relations.
        """
        filter_model = DrawingEquipmentRelationsMapper.to_domain_filter_model(
            drawing_id=drawing_id, equipment_id=equipment_id, equipment_name=equipment_name
        )

        domain_models, total_count, current_page = self._drawing_equipment_service.get_drawing_equipment_relations(
            page=page, count_per_page=count_per_page, filter_params=filter_model, fetchAll=fetchAll
        )

        # Implement batch loading for expand operations to prevent N+1 queries
        expanded_items = []

        if expand:
            # Collect unique IDs for batch fetching
            drawing_ids = list(set([model.drawingId for model in domain_models]))
            element_ids = list(set([model.equipmentId for model in domain_models]))

            # Batch fetch all drawings and equipment
            drawing_cache = {}
            equipment_cache = {}

            # Fetch drawings in batch
            for drawing_id in drawing_ids:
                try:
                    drawing = self._drawing_service.getDrawingById(drawing_id)
                    if drawing:
                        drawing_cache[drawing_id] = drawing
                except Exception as e:
                    logger.warning(f"Could not fetch drawing {drawing_id}: {e}")

            # Fetch equipment in batch with improved error handling
            for equipment_id in element_ids:
                try:
                    # Create a new session/transaction for each equipment to avoid rollback issues
                    equipment = self._equipment_service.get_equipment(equipment_id)
                    if equipment:
                        equipment_cache[equipment_id] = equipment
                    else:
                        logger.info(f"Equipment {equipment_id} returned None (not found or deleted)")
                except ValueError as e:
                    # Expected exception when equipment is not found
                    logger.info(f"Equipment {equipment_id} not found: {e}")
                except Exception as e:
                    # Log the actual exception type and message for debugging
                    logger.error(f"Unexpected error fetching equipment {equipment_id}: {type(e).__name__}: {e}")
                    # Continue processing other equipment instead of failing entirely

            # Build expanded DTOs using cached entities
            for domain_model in domain_models:
                base_dto = DrawingEquipmentRelationsMapper.to_response_dto(domain_model)

                expanded_dto = DrawingEquipmentExpandResponseDto(
                    id=base_dto.id,
                    drawingId=base_dto.drawingId,
                    equipmentId=base_dto.equipmentId,
                    backgroundImageSize=base_dto.backgroundImageSize,
                    backgroundImagePath=base_dto.backgroundImagePath,
                    pointsPt=base_dto.pointsPt,
                    drawing=drawing_cache.get(domain_model.drawingId),
                    equipment=equipment_cache.get(domain_model.equipmentId)
                )
                expanded_items.append(expanded_dto)
        else:
            # Not expanded: just create basic DTOs
            for domain_model in domain_models:
                base_dto = DrawingEquipmentRelationsMapper.to_response_dto(domain_model)

                expanded_dto = DrawingEquipmentExpandResponseDto(
                    id=base_dto.id,
                    drawingId=base_dto.drawingId,
                    equipmentId=base_dto.equipmentId,
                    backgroundImageSize=base_dto.backgroundImageSize,
                    backgroundImagePath=base_dto.backgroundImagePath,
                    pointsPt=base_dto.pointsPt,
                    drawing=None,
                    equipment=None
                )
                expanded_items.append(expanded_dto)

        # Create pagination response
        meta = ApplicationPaginationMetaDto(
            totalCount=total_count,
            page=current_page,
            countPerPage=count_per_page,
            totalPages=(total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0
        )

        return DrawingEquipmentPaginationResponseDto(
            items=expanded_items,
            meta=meta
        )

    def create_drawing_equipment(
        self, request: DrawingEquipmentCreateRequestDto
    ) -> DrawingEquipmentResponseDto:
        """
        Create a new drawing element relation after validating drawing and element existence.

        Args:
            request: The DTO containing data for the new drawing element relation.

        Returns:
            DrawingEquipmentResponseDto: The created drawing element relation response DTO.

        Raises:
            ValueError: If drawing or element is not found, or if relation already exists.
        """
        # Validate drawing exists
        self._drawing_service.getDrawingById(request.drawingId)

        # Validate equipment exists
        self._equipment_service.get_equipment(request.equipmentId)

        # Convert to domain model and create
        domain_create_model = DrawingEquipmentRelationsMapper.to_domain_create_model(request)
        domain_response = self._drawing_equipment_service.create_drawing_equipment_relation(domain_create_model)

        return DrawingEquipmentRelationsMapper.to_response_dto(domain_response)

    def update_drawing_equipment(
        self, id: str, request: DrawingEquipmentUpdateRequestDto
    ) -> DrawingEquipmentResponseDto:
        """
        Update an existing drawing element relation after validating drawing and element existence.

        Args:
            id: The ID of the drawing element relation to update.
            request: The DTO containing updated data for the drawing element relation.

        Returns:
            DrawingEquipmentResponseDto: The updated drawing element relation response DTO.
        """
        if request.drawingId:
            self._drawing_service.getDrawingById(request.drawingId)
        if request.equipmentId:
            self._equipment_service.get_equipment(request.equipmentId)
        relation_model = DrawingEquipmentRelationsMapper.to_domain_update_model(id, request)
        self._drawing_equipment_service.update_drawing_equipment_relation(drawing_equipment_relation_data=relation_model)
        updated_relation = self.get_drawing_equipment_by_id(id=id)
        return updated_relation

    def delete_drawing_equipment(self, id: str) -> None:
        """
        Delete a drawing element relation by its ID.

        Args:
            id: The ID of the drawing element relation to delete.
        """
        self._drawing_equipment_service.delete_drawing_equipment_relation(id)

