from typing import List, Optional, Tuple

from app.domain.models.floor_models import (
    DomainFloorCreateModel,
    DomainFloorFilterModel,
    DomainFloorResponseModel,
    DomainFloorUpdateModel,
)


class FloorRepositoryInterface:
    """Interface for floor repository operations."""

    def get_by_id(self, floor_id: str) -> Optional[DomainFloorResponseModel]:
        """Get a floor by id."""
        pass

    def get_list(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorFilterModel] = None,
    ) -> Tuple[List[DomainFloorResponseModel], int]:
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
        """
        pass

    def create(self, floor: DomainFloorCreateModel) -> DomainFloorResponseModel:
        """Create a new floor."""
        pass

    def update(
        self, floor_id: str, floor: DomainFloorUpdateModel
    ) -> Optional[DomainFloorResponseModel]:
        """Update an existing floor."""
        pass

    def soft_delete(self, floor_id: str) -> bool:
        """
        Soft delete a floor by setting its deleted_at timestamp.

        Args:
            floor_id: The ID of the floor to soft delete

        Returns:
            True if the floor was successfully soft deleted, False otherwise
        """
        pass

    def permanently_delete(self, floor_id: str) -> bool:
        """
        Permanently delete a floor from the database.

        Args:
            floor_id: The ID of the floor to permanently delete

        Returns:
            True if the floor was successfully deleted, False otherwise
        """
        pass

    def delete(self, floor_id: str) -> bool:
        """
        Delete a floor (soft delete).

        Note: This is maintained for backwards compatibility.
        Use soft_delete() for clarity.

        Args:
            floor_id: The ID of the floor to delete

        Returns:
            True if the floor was successfully deleted, False otherwise
        """
        pass
