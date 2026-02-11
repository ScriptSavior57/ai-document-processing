from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_equipment_relations_models import (
    DomainDrawingEquipmentRelationsCreateModel,
    DomainDrawingEquipmentRelationsFilterModel,
    DomainDrawingEquipmentRelationsResponseModel,
    DomainDrawingEquipmentRelationsUpdateModel,
)


class DrawingEquipmentServiceInterface(ABC):
    """Interface for Drawing Equipment Relation service"""

    @abstractmethod
    def get_drawing_equipment_relation(
        self, id: str
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Retrieve a drawing equipment relation by its ID.

        Args:
            id: The ID of the drawing equipment relation to retrieve.

        Returns:
            The drawing equipment relation domain model.
        """
        pass

    @abstractmethod
    def get_drawing_equipment_relations(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingEquipmentRelationsFilterModel] = None
    ) -> Tuple[List[DomainDrawingEquipmentRelationsResponseModel], int]:
        """
        Retrieve paginated drawing equipment relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.

        Returns:
            Tuple of (list of drawing equipment relation domain models, total count).
        """
        pass

    @abstractmethod
    def create_drawing_equipment_relation(self, domain_create_model: DomainDrawingEquipmentRelationsCreateModel) -> DomainDrawingEquipmentRelationsCreateModel:
        """
        Create a new drawing equipment relation.

        Args:
            domain_create_model: Domain model with drawing equipment relation creation data.

        Returns:
            The created drawing equipment relation as a domain model.
        """
        pass

    @abstractmethod
    def update_drawing_equipment_relation(
        self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsCreateModel
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Update an existing drawing equipment relation.

        Args:
            drawing_equipment_relation_data: Domain model with drawing equipment relation update data.

        Returns:
            The updated drawing equipment relation as a domain model.
        """
        pass

    @abstractmethod
    def delete_drawing_equipment_relation(
        self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsUpdateModel
    ) -> DomainDrawingEquipmentRelationsResponseModel:
        """
        Delete a drawing equipment relation.

        Args:
            drawing_equipment_relation_data: Domain model with drawing equipment relation update data.

        Returns:
            The deleted drawing equipment relation as a domain model.
        """
        pass
