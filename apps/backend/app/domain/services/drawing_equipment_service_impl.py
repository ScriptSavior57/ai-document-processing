"""Drawing Equipment Relation service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.drawing_equipment_repository_interface import (
    DrawingEquipmentRepositoryInterface,
)
from app.domain.interfaces.drawing_equipment_service_interface import (
    DrawingEquipmentServiceInterface,
)
from app.domain.models.drawing_equipment_relations_models import (
    DomainDrawingEquipmentRelationsCreateModel,
    DomainDrawingEquipmentRelationsFilterModel,
    DomainDrawingEquipmentRelationsResponseModel,
    DomainDrawingEquipmentRelationsUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainDrawingEquipmentServiceImpl(DrawingEquipmentServiceInterface):
    """Implementation of the Drawing Equipment Relation service in the domain layer."""

    def __init__(
        self,
        drawing_equipment_repository: DrawingEquipmentRepositoryInterface,
    ):
        self._drawing_equipment_repository = drawing_equipment_repository

    def get_drawing_equipment_relation(
        self, id: str
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Retrieve a single drawing equipment relation by its ID.

        Args:
            id: The ID of the drawing equipment relation to retrieve.

        Returns:
            DomainDrawingEquipmentRelationsResponseModel: The drawing equipment relation domain model.

        Raises:
            ValueError: If the drawing equipment relation is not found.
        """
        drawing_equipment_relation = self._drawing_equipment_repository.get_by_id(
            drawing_equipment_relation_id=id,
        )
        if drawing_equipment_relation is None:
            raise ValueError("Drawing Equipment Relation not found")

        return drawing_equipment_relation

    def get_drawing_equipment_relations(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingEquipmentRelationsFilterModel] = None, fetchAll: bool = False
    ) -> Tuple[List[DomainDrawingEquipmentRelationsResponseModel], int, int]:
        """
        Get paginated Drawing Equipment Relations.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (list of Drawing Equipment Relation domain models, total count)

        Raises:
            ValueError: If Drawing Equipment Relations not found
        """
        relations, total_count, total_pages = self._drawing_equipment_repository.get_paginated(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params,
            fetchAll=fetchAll
        )

        if relations is None:
            raise ValueError("Drawing Equipment Relations not found")

        return relations, total_count, total_pages

    def create_drawing_equipment_relation(
        self, drawing_equipment_reations_data: DomainDrawingEquipmentRelationsCreateModel
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Create a new Drawing Equipment Relation.

        Args:
            Drawing Equipment Relation_data: Domain model with Drawing Equipment Relation creation data

        Returns:
            Created Drawing Equipment Relation as domain model
        """
        return self._drawing_equipment_repository.create(drawing_equipment_reations_data)

    def update_drawing_equipment_relation(
        self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsUpdateModel
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Update an existing Drawing Equipment Relation.

        Args:
            Drawing Equipment Relation_data: Domain model with Drawing Equipment Relation update data

        Returns:
            Updated Drawing Equipment Relation as domain model

        Raises:
            ValueError: If Drawing Equipment Relation not found
        """
        # First check if Drawing Equipment Relation exists
        drawing_equipment_relation = self._drawing_equipment_repository.get_by_id(drawing_equipment_relation_data.id)
        if drawing_equipment_relation is None:
            raise ValueError(f"Drawing Equipment Relation with ID {drawing_equipment_relation_data.id} not found")

        return self._drawing_equipment_repository.update(drawing_equipment_relation_data)

    def delete_drawing_equipment_relation(self, id: str) -> None:
        """
        Delete a Drawing Equipment Relation by ID (soft delete).

        Args:
            id: ID of the Drawing Equipment Relation to delete

        Raises:
            ValueError: If Drawing Equipment Relation not found
        """
        # First check if Drawing Equipment Relation exists
        drawing_equipment_relation = self._drawing_equipment_repository.get_by_id(id)
        if drawing_equipment_relation is None:
            raise ValueError(f"Drawing Equipment Relation with ID {id} not found")

        return self._drawing_equipment_repository.delete(id)
