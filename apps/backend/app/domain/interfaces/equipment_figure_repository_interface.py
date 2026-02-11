from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.equipment_figure_models import (
    DomainEquipmentFigureCreateModel,
    DomainEquipmentFigureFilterModel,
    DomainEquipmentFigureResponseModel,
    DomainEquipmentFigureUpdateModel,
)


class EquipmentFigureRepositoryInterface(ABC):
    """Interface for equipment figure relation repository"""

    @abstractmethod
    def get_by_id(self, equipment_figure_id: str, expand: bool = False) -> Optional[DomainEquipmentFigureResponseModel]:
        """Get equipment figure relation by ID with optional expanded data"""
        pass

    @abstractmethod
    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentFigureFilterModel] = None,
        expand: bool = False
    ) -> Tuple[List[DomainEquipmentFigureResponseModel], int]:
        """
        Get equipment figure relations with pagination and optional filtering.
        Returns a tuple of (equipment figure relations, total_count)
        """
        pass

    @abstractmethod
    def create(self, equipment_figure_data: DomainEquipmentFigureCreateModel) -> DomainEquipmentFigureResponseModel:
        """Create a new equipment figure relation"""
        pass

    @abstractmethod
    def update(self, equipment_figure_data: DomainEquipmentFigureUpdateModel) -> DomainEquipmentFigureResponseModel:
        """Update an existing equipment figure relation"""
        pass

    @abstractmethod
    def delete(self, equipment_figure_id: str) -> None:
        """Delete an equipment figure relation by ID"""
        pass
