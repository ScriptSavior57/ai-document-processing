import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.equipment_figure_repository_interface import (
    EquipmentFigureRepositoryInterface,
)
from app.domain.interfaces.equipment_figure_service_interface import (
    EquipmentFigureServiceInterface,
)
from app.domain.models.equipment_figure_models import (
    DomainEquipmentFigureCreateModel,
    DomainEquipmentFigureFilterModel,
    DomainEquipmentFigureResponseModel,
    DomainEquipmentFigureUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainEquipmentFigureServiceImpl(EquipmentFigureServiceInterface):
    """Domain service implementation for equipment figure relations"""

    def __init__(self, repository: EquipmentFigureRepositoryInterface):
        self.repository = repository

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
        try:
            relation = self.repository.get_by_id(id, expand)
            if not relation:
                raise ValueError(f"Equipment figure relation with ID {id} not found")
            return relation
        except Exception as e:
            logger.error(f"Error getting equipment figure relation {id}: {str(e)}")
            raise e

    def get_equipment_figure_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentFigureFilterModel] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainEquipmentFigureResponseModel], int]:
        """
        Retrieve paginated equipment figure relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.
            expand: Whether to include related entities.
            fetchAll: Whether to fetch all data without pagination.

        Returns:
            Tuple of (list of equipment figure relation domain models, total count).
        """
        try:
            return self.repository.get_paginated(page, count_per_page, filter_params, expand, fetchAll)
        except Exception as e:
            logger.error(f"Error getting equipment figure relations: {str(e)}")
            raise e

    def create_equipment_figure_relation(
        self, domain_create_model: DomainEquipmentFigureCreateModel
    ) -> DomainEquipmentFigureResponseModel:
        """
        Create a new equipment figure relation.

        Args:
            domain_create_model: Domain model with equipment figure relation creation data.

        Returns:
            The created equipment figure relation as a domain model.
        """
        try:
            return self.repository.create(domain_create_model)
        except Exception as e:
            logger.error(f"Error creating equipment figure relation: {str(e)}")
            raise e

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
        try:
            # Set the ID in the update model
            domain_update_model.id = id
            return self.repository.update(domain_update_model)
        except Exception as e:
            logger.error(f"Error updating equipment figure relation {id}: {str(e)}")
            raise e

    def delete_equipment_figure_relation(self, id: str) -> None:
        """
        Delete an equipment figure relation.

        Args:
            id: The ID of the equipment figure relation to delete.
        """
        try:
            self.repository.delete(id)
        except Exception as e:
            logger.error(f"Error deleting equipment figure relation {id}: {str(e)}")
            raise e
