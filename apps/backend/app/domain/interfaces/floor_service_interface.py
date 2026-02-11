"""Interface for floor domain service."""

from typing import List, Optional, Tuple

from app.domain.models.floor_models import (
    DomainFloorCreateModel,
    DomainFloorFilterModel,
    DomainFloorResponseModel,
    DomainFloorUpdateModel,
)


class DomainFloorServiceInterface:
    """Interface defining floor operations at the domain layer."""

    def get_floor(self, floor_id: str) -> Optional[DomainFloorResponseModel]:
        """
        Get a floor by its ID.

        Args:
            floor_id: The ID of the floor to retrieve

        Returns:
            Floor domain model or None if not found
        """
        pass

    def get_floors(
        self,
        page: int = 1,
        count_per_page: int = 10,
        filter_params: Optional[DomainFloorFilterModel] = None,
    ) -> Tuple[List[DomainFloorResponseModel], int, int]:
        """
        Get a list of floors with pagination and filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters

        Returns:
            Tuple containing:
            - List of floor domain models
            - Total count of floors (for pagination)
            - Total pages (calculated based on count_per_page and total count)
        """
        pass

    def create_floor(self, floor: DomainFloorCreateModel) -> DomainFloorResponseModel:
        """
        Create a new floor.

        Args:
            floor: Floor domain model with creation data

        Returns:
            Created floor domain model with ID and timestamps
        """
        pass

    def update_floor(
        self, floor_id: str, floor: DomainFloorUpdateModel
    ) -> Optional[DomainFloorResponseModel]:
        """
        Update an existing floor.

        Args:
            floor_id: ID of the floor to update
            floor: Floor domain model with update data

        Returns:
            Updated floor domain model or None if floor not found
        """
        pass

    def soft_delete_floor(self, floor_id: str) -> bool:
        """
        Soft delete a floor by setting the deleted_at timestamp.

        Args:
            floor_id: The ID of the floor to soft delete

        Returns:
            True if the floor was successfully soft deleted, False otherwise
        """
        pass

    def permanently_delete_floor(self, floor_id: str) -> bool:
        """
        Permanently delete a floor from the database.

        Args:
            floor_id: The ID of the floor to permanently delete

        Returns:
            True if the floor was successfully deleted, False otherwise
        """
        pass

    def delete_floor(self, floor_id: str) -> bool:
        """
        Delete a floor (soft delete).

        Note: This is maintained for backwards compatibility.
        Use soft_delete_floor() for clarity.

        Args:
            floor_id: The ID of the floor to delete

        Returns:
            True if the floor was successfully deleted, False otherwise
        """
        pass

    def export_floors_by_job_id(self, job_id: str) -> List[DomainFloorResponseModel]:
        """
        Export all floors for a specific job

        Args:
            job_id: The ID of the job to export floors for

        Returns:
            List of all floors for the job
        """
        pass
