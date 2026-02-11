import math
from typing import List, Optional, Tuple

from app.domain.interfaces.equipment.equipment_repository_interface import (
    EquipmentRepositoryInterface,
)
from app.domain.interfaces.equipment_service_interface import (
    DomainEquipmentServiceInterface,
)
from app.domain.models.equipment_models import (
    DomainEquipmentCreateModel,
    DomainEquipmentFilterModel,
    DomainEquipmentPaginationModel,
    DomainEquipmentResponseModel,
    DomainEquipmentUpdateModel,
)


class DomainEquipmentServiceImpl(DomainEquipmentServiceInterface):
    """Implementation of domain equipment service."""

    def __init__(self, equipment_repository: EquipmentRepositoryInterface):
        """
        Initialize with equipment repository.

        Args:
            equipment_repository: Required repository implementation
        """
        if equipment_repository is None:
            raise ValueError("equipment_repository is required")

        self._equipment_repository = equipment_repository
        # Access to the db session for expand operations
        if hasattr(self._equipment_repository, "_db"):
            self._db = self._equipment_repository._db

    def get_equipment(self, equipment_id: str) -> Optional[DomainEquipmentResponseModel]:
        """
        Get an equipment by ID.

        Args:
            equipment_id: The ID of the equipment to retrieve

        Returns:
            Equipment domain model or None if not found
        """
        return self._equipment_repository.get_by_id(equipment_id)

    def get_equipments(self) -> List[DomainEquipmentResponseModel]:
        """
        Get all equipments.

        Returns:
            List of equipment domain models
        """
        return self._equipment_repository.get_all()

    def get_equipments_paginated(
        self,
        pagination: DomainEquipmentPaginationModel,
        filter_params: Optional[DomainEquipmentFilterModel] = None,
    ) -> Tuple[List[DomainEquipmentResponseModel], DomainEquipmentPaginationModel]:
        """
        Get equipments with pagination and optional filtering.

        Args:
            pagination: Pagination parameters including page and count_per_page
            filter_params: Optional filter criteria

        Returns:
            Tuple of (equipments list, updated pagination with total counts)
        """
        # Get paginated equipments from repository
        equipments, total_count = self._equipment_repository.get_paginated(
            pagination=pagination,
            filter_params=filter_params,
        )

        # Update pagination model with totals
        pagination.total = total_count
        pagination.total_pages = (
            math.ceil(total_count / pagination.count_per_page) if total_count > 0 else 0
        )

        return equipments, pagination

    def create_equipment(
        self, equipment: DomainEquipmentCreateModel
    ) -> DomainEquipmentResponseModel:
        """
        Create a new Equipment.

        Args:
            equipment: Equipment domain model with creation data

        Returns:
            Created equipment domain model with ID and timestamps
        """
        return self._equipment_repository.create(equipment)

    def update_equipment(
        self, equipment_id: str, equipment: DomainEquipmentUpdateModel
    ) -> Optional[DomainEquipmentResponseModel]:
        """
        Update an existing Equipment.

        Args:
            equipment_id: ID of the equipment to update
            equipment: Equipment domain model with update data

        Returns:
            Updated equipment domain model or None if equipment not found
        """
        # Verify equipment exists
        existing = self._equipment_repository.get_by_id(equipment_id)
        if not existing:
            return None

        # Update equipment using repository
        return self._equipment_repository.update(equipment_id, equipment)

    def delete_equipment(self, equipment_id: str) -> bool:
        """
        Delete an equipment (soft delete).

        This sets the deleted_at timestamp instead of removing the record.

        Args:
            equipment_id: The ID of the equipment to delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self._equipment_repository.delete(equipment_id)
            return True
        except Exception:
            return False

    def soft_delete_equipment(self, equipment_id: str) -> bool:
        """
        Legacy method - use delete_equipment() instead.
        Soft delete an equipment by setting the deleted_at timestamp.

        Args:
            equipment_id: The ID of the equipment to soft delete

        Returns:
            True if the equipment was successfully soft deleted, False otherwise
        """
        return self._equipment_repository.soft_delete(equipment_id)

    def permanently_delete_equipment(self, equipment_id: str) -> bool:
        """
        Legacy method - use hard_delete_equipment() instead.
        Permanently delete an equipment from the database.

        Args:
            equipment_id: The ID of the equipment to permanently delete

        Returns:
            True if the equipment was successfully deleted, False otherwise
        """
        return self._equipment_repository.permanently_delete(equipment_id)

    def hard_delete_equipment(self, equipment_id: str) -> bool:
        """
        Hard delete an equipment from the database.

        This permanently removes the record from the database.

        Args:
            equipment_id: The ID of the equipment to permanently delete

        Returns:
            True if successful, False otherwise
        """
        try:
            self._equipment_repository.hard_delete(equipment_id)
            return True
        except Exception:
            return False

    def export_equipments_by_job_id(self, job_id: str) -> List[DomainEquipmentResponseModel]:
        """Export all equipments for a specific job"""
        # Create filter with job_id
        filter_params = DomainEquipmentFilterModel(job_id=job_id)

        # Create pagination to get all equipments
        pagination = DomainEquipmentPaginationModel(
            page=1,
            count_per_page=10000  # Large number to get all equipments
        )

        # Use the existing get_equipments_paginated method with job_id filter
        equipments, _ = self._equipment_repository.get_paginated(
            pagination=pagination,
            filter_params=filter_params
        )
        return equipments
