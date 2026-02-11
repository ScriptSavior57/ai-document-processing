from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_equipment_relations_models import (
    DomainDrawingEquipmentRelationsCreateModel,
    DomainDrawingEquipmentRelationsFilterModel,
    DomainDrawingEquipmentRelationsResponseModel,
    DomainDrawingEquipmentRelationsUpdateModel,
)


class DrawingEquipmentRepositoryInterface(ABC):
    """Interface for drawing equipment relation repository"""

    @abstractmethod
    def get_by_id(self, drawing_equipment_relation_id: str) -> Optional[DomainDrawingEquipmentRelationsResponseModel]:
        """Get drawing equipment relation by ID with expanded data"""
        pass

    @abstractmethod
    def get_paginated(
        self, filter_params: Optional[DomainDrawingEquipmentRelationsFilterModel] = None
    ) -> Tuple[List[DomainDrawingEquipmentRelationsResponseModel], int]:
        """
        Get drawing equipment relations with pagination and optional filtering.
        Returns a tuple of (drawing equipment relations, total_count)
        """
        pass

    @abstractmethod
    def create(self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsCreateModel) -> DomainDrawingEquipmentRelationsResponseModel:
        """Create a new drawing equipment relation"""
        pass

    @abstractmethod
    def update(self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsUpdateModel) -> DomainDrawingEquipmentRelationsResponseModel:
        """Update an existing drawing equipment relation"""
        pass

    @abstractmethod
    def delete(self, drawing_equipment_relation_id: str) -> None:
        """Soft delete a drawing equipment relation by ID"""
        pass
