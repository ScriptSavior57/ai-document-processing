"""Floor service implementation in the domain layer."""

import math
from typing import List, Optional, Tuple

from app.domain.interfaces.floor.floor_repository_interface import (
    FloorRepositoryInterface,
)
from app.domain.interfaces.floor_service_interface import DomainFloorServiceInterface
from app.domain.models.floor_models import (
    DomainFloorCreateModel,
    DomainFloorFilterModel,
    DomainFloorResponseModel,
    DomainFloorUpdateModel,
)


class DomainFloorServiceImpl(DomainFloorServiceInterface):
    """Implementation of the floor service in the domain layer."""

    def __init__(
        self, floor_repository: FloorRepositoryInterface
    ):
        """
        Initialize with floor repository.

        Args:
            floor_repository: Required repository implementation
        """
        if floor_repository is None:
            raise ValueError("floor_repository is required")

        self.floor_repository = floor_repository

    def get_floor(self, floor_id: str) -> Optional[DomainFloorResponseModel]:
        """
        Get a floor by its ID.

        Args:
            floor_id: The ID of the floor to retrieve

        Returns:
            Floor domain model or None if not found
        """
        return self.floor_repository.get_by_id(floor_id)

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
        floors, total_count = self.floor_repository.get_list(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params,
        )

        # Calculate total pages
        total_pages = math.ceil(total_count / count_per_page) if total_count > 0 else 0

        return floors, total_count, total_pages

    def create_floor(self, floor: DomainFloorCreateModel) -> DomainFloorResponseModel:
        """
        Create a new floor.

        Args:
            floor: Floor domain model with creation data

        Returns:
            Created floor domain model with ID and timestamps
        """
        return self.floor_repository.create(floor)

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
        return self.floor_repository.update(floor_id, floor)

    def soft_delete_floor(self, floor_id: str) -> bool:
        """
        Soft delete a floor by setting the deleted_at timestamp.

        Args:
            floor_id: The ID of the floor to soft delete

        Returns:
            True if the floor was successfully soft deleted, False otherwise
        """
        return self.floor_repository.soft_delete(floor_id)

    def permanently_delete_floor(self, floor_id: str) -> bool:
        """
        Permanently delete a floor from the database.

        Args:
            floor_id: The ID of the floor to permanently delete

        Returns:
            True if the floor was successfully deleted, False otherwise
        """
        return self.floor_repository.permanently_delete(floor_id)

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
        return self.floor_repository.delete(floor_id)

    def export_floors_by_job_id(self, job_id: str) -> List[DomainFloorResponseModel]:
        """Export all floors for a specific job"""
        # Create filter with job_id
        filter_params = DomainFloorFilterModel(job_id=job_id)

        # Use the existing get_floors method with job_id filter
        # Set a high count_per_page to get all floors for the job
        floors, _ = self.floor_repository.get_list(
            page=1,
            count_per_page=10000,  # Large number to get all floors
            filter_params=filter_params
        )
        return floors
