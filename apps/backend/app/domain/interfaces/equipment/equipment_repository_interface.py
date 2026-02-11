from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.equipment_models import (
    DomainEquipmentCreateModel,
    DomainEquipmentFilterModel,
    DomainEquipmentPaginationModel,
    DomainEquipmentResponseModel,
    DomainEquipmentUpdateModel,
)


class EquipmentRepositoryInterface(ABC):
    """Interface for the equipment repository."""

    @abstractmethod
    def get_by_id(self, equipment_id: str) -> Optional[DomainEquipmentResponseModel]:
        """Get an equipment by ID."""
        pass

    @abstractmethod
    def get_all(self) -> List[DomainEquipmentResponseModel]:
        """Get all equipments."""
        pass

    @abstractmethod
    def get_paginated(
        self,
        pagination: DomainEquipmentPaginationModel,
        filter_params: Optional[DomainEquipmentFilterModel] = None,
    ) -> Tuple[List[DomainEquipmentResponseModel], int]:
        """
        Get equipments with pagination and optional filtering.
        Returns a tuple of (equipments, total_count)
        """
        pass

    @abstractmethod
    def create(self, equipment: DomainEquipmentCreateModel) -> DomainEquipmentResponseModel:
        """Create a new Equipment."""
        pass

    @abstractmethod
    def update(
        self, equipment_id: str, equipment: DomainEquipmentUpdateModel
    ) -> Optional[DomainEquipmentResponseModel]:
        """Update an existing Equipment."""
        pass

    @abstractmethod
    def delete(self, equipment_id: str) -> None:
        """Soft delete an equipment by its ID."""
        pass

    @abstractmethod
    def hard_delete(self, equipment_id: str) -> None:
        """Hard delete an equipment by its ID."""
        pass

    @abstractmethod
    def soft_delete(self, equipment_id: str) -> bool:
        """
        DEPRECATED: Legacy method for backward compatibility. Use delete() instead.
        Soft delete an equipment by setting the deleted_at timestamp.
        """
        pass

    @abstractmethod
    def permanently_delete(self, equipment_id: str) -> bool:
        """
        DEPRECATED: Legacy method for backward compatibility. Use hard_delete() instead.
        Permanently delete an equipment from the database.
        """
        pass
