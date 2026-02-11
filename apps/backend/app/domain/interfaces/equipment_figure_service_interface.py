from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.equipment_figure_models import (
    DomainEquipmentFigureCreateModel,
    DomainEquipmentFigureFilterModel,
    DomainEquipmentFigureResponseModel,
    DomainEquipmentFigureUpdateModel,
)


class EquipmentFigureServiceInterface(ABC):
    """Interface for Equipment Figure Relation service"""

    @abstractmethod
    def get_equipment_figure_relation(
        self, id: str, expand: bool = False
    ) -> DomainEquipmentFigureResponseModel:
        """
        Retrieve an equipment figure relation by its ID.

        Args:
            id: The ID of the equipment figure relation to retrieve.
            expand: Whether to include related entities.

        Returns:
            The equipment figure relation domain model.
        """
        pass

    @abstractmethod
    def get_equipment_figure_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentFigureFilterModel] = None,
        expand: bool = False
    ) -> Tuple[List[DomainEquipmentFigureResponseModel], int]:
        """
        Retrieve paginated equipment figure relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.
            expand: Whether to include related entities.

        Returns:
            Tuple of (list of equipment figure relation domain models, total count).
        """
        pass

    @abstractmethod
    def create_equipment_figure_relation(self, domain_create_model: DomainEquipmentFigureCreateModel) -> DomainEquipmentFigureResponseModel:
        """
        Create a new equipment figure relation.

        Args:
            domain_create_model: Domain model with equipment figure relation creation data.

        Returns:
            The created equipment figure relation as a domain model.
        """
        pass

    @abstractmethod
    def update_equipment_figure_relation(
        self, id: str, domain_update_model: DomainEquipmentFigureUpdateModel
    ) -> DomainEquipmentFigureResponseModel:
        """
        Update an existing equipment figure relation.

        Args:
            id: The ID of the equipment figure relation to update.
            domain_update_model: Domain model with equipment figure relation update data.

        Returns:
            The updated equipment figure relation as a domain model.
        """
        pass

    @abstractmethod
    def delete_equipment_figure_relation(
        self, id: str
    ) -> None:
        """
        Delete an equipment figure relation.

        Args:
            id: The ID of the equipment figure relation to delete.
        """
        pass
