from typing import List, Optional, Tuple

from app.domain.models.equipment_models import (
    DomainEquipmentCreateModel,
    DomainEquipmentFilterModel,
    DomainEquipmentPaginationModel,
    DomainEquipmentResponseModel,
    DomainEquipmentUpdateModel,
)


class DomainEquipmentServiceInterface:
    """Interface for the domain equipment service."""

    def get_equipment(self, equipment_id: str) -> Optional[DomainEquipmentResponseModel]:
        """Get an equipment by ID."""
        pass

    def get_equipments(self) -> List[DomainEquipmentResponseModel]:
        """Get all equipments."""
        pass

    def get_equipments_paginated(
        self,
        pagination: DomainEquipmentPaginationModel,
        filter_params: Optional[DomainEquipmentFilterModel] = None,
    ) -> Tuple[List[DomainEquipmentResponseModel], DomainEquipmentPaginationModel]:
        """
        Get equipments with pagination and optional filtering.
        Returns a tuple of (equipments, pagination_with_counts)
        """
        pass

    def create_equipment(
        self, equipment: DomainEquipmentCreateModel
    ) -> DomainEquipmentResponseModel:
        """Create a new Equipment."""
        pass

    def update_equipment(
        self, equipment_id: str, equipment: DomainEquipmentUpdateModel
    ) -> Optional[DomainEquipmentResponseModel]:
        """Update an existing Equipment."""
        pass

    def delete_equipment(self, equipment_id: str) -> bool:
        """Delete an equipment by ID (soft delete). Returns True if successful."""
        pass

    def hard_delete_equipment(self, equipment_id: str) -> bool:
        """Hard delete an equipment by ID. Returns True if successful."""
        pass

    def soft_delete_equipment(self, equipment_id: str) -> bool:
        """
        DEPRECATED: Legacy method for backward compatibility. Use delete_equipment() instead.
        Soft delete an equipment by ID (set deleted_at timestamp). Returns True if successful.
        """
        pass

    def permanently_delete_equipment(self, equipment_id: str) -> bool:
        """
        DEPRECATED: Legacy method for backward compatibility. Use hard_delete_equipment() instead.
        Permanently delete an equipment by ID. Returns True if successful.
        """
        pass

    def export_equipments_by_job_id(self, job_id: str) -> List[DomainEquipmentResponseModel]:
        """
        Export all equipments for a specific job

        Args:
            job_id: The ID of the job to export equipments for

        Returns:
            List of all equipments for the job
        """
        pass
