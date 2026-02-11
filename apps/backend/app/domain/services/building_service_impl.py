"""Building service implementation in the domain layer."""

from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.domain.interfaces.building.building_repository_interface import (
    BuildingRepositoryInterface,
)
from app.domain.interfaces.building_service_interface import (
    DomainBuildingServiceInterface,
)
from app.domain.models.building_models import (
    DomainBuildingCreateModel,
    DomainBuildingFilterModel,
    DomainBuildingPaginationModel,
    DomainBuildingResponseModel,
    DomainBuildingUpdateModel,
)
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)


class BuildingServiceImpl(DomainBuildingServiceInterface):
    """Implementation of the building service in the domain layer."""

    def __init__(
        self,
        building_repository: Optional[BuildingRepositoryInterface] = None,
        db_session: Optional[Session] = None
    ):
        """
        Initialize with building repository.

        Args:
            building_repository: Optional repository implementation
            db_session: Optional database session (for legacy compatibility)
        """
        if building_repository is None:
            # Fallback: create repository with provided db_session (safe, no new connection)
            if db_session is None:
                raise ValueError("Either building_repository or db_session must be provided")
            building_repository = BuildingRepositoryImpl(db_session)

        self.building_repository = building_repository

        # Access to the session for update_building
        if hasattr(self.building_repository, "session"):
            self.session = self.building_repository.session

    def get_building(self, building_id: str) -> Optional[DomainBuildingResponseModel]:
        """
        Get a building by its ID with expanded data.

        Args:
            building_id: The ID of the building to retrieve

        Returns:
            Building domain model or None if not found
        """
        return self.building_repository.get_by_id(building_id)

    def get_buildings(self) -> List[DomainBuildingResponseModel]:
        """
        Get all buildings that are not soft-deleted.

        Returns:
            List of building domain models
        """
        return self.building_repository.get_all()

    def get_buildings_paginated(
        self,
        pagination: DomainBuildingPaginationModel,
        filter_params: Optional[DomainBuildingFilterModel] = None,
        sortBy: Optional[List[str]] = None,
        deleted: bool = False,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None,
    ) -> Tuple[List[DomainBuildingResponseModel], DomainBuildingPaginationModel]:
        """
        Get paginated buildings with optional filtering.

        Args:
            pagination: Domain pagination model with page and count_per_page
            filter_params: Optional filter parameters
            sortBy: Optional sort parameters
            deleted: Whether to include soft-deleted buildings
            user_id: Filter buildings by user's job associations
            user_role: User role for permission-based filtering

        Returns:
            Tuple of (list of domain models, updated pagination with total count)
        """
        buildings, total_count = self.building_repository.get_paginated(
            pagination, filter_params, sortBy, deleted, user_id, user_role
        )

        # Update pagination with total count and calculate total pages
        updated_pagination = DomainBuildingPaginationModel(
            page=pagination.page,
            count_per_page=pagination.count_per_page,
            total=total_count,
        )

        return buildings, updated_pagination

    def create_building(
        self, building: DomainBuildingCreateModel
    ) -> DomainBuildingResponseModel:
        """
        Create a new building.

        Args:
            building: Domain model with building data

        Returns:
            Created building domain model
        """
        return self.building_repository.create(building)

    def update_building(
        self, building_id: str, building: DomainBuildingUpdateModel
    ) -> Optional[DomainBuildingResponseModel]:
        """
        Update an existing building.

        Args:
            building_id: ID of the building to update
            building: Domain model with update data

        Returns:
            Updated building domain model or None if not found
        """
        # Ensure the building_id is set in the building data
        building.id = building_id
        return self.building_repository.update(building)

    def soft_delete_building(self, building_id: str) -> bool:
        """
        Soft delete a building by setting the deleted_at timestamp.
        Automatically cascades to related drawings through jobs.

        Args:
            building_id: ID of the building to soft delete

        Returns:
            True if successfully deleted, False if building not found

        Raises:
            ValueError: If building has associated jobs that prevent deletion
        """
        return self.building_repository.soft_delete(building_id)

    def hard_delete_building(self, building_id: str) -> bool:
        """
        Hard delete a building by permanently removing it from the database.

        Args:
            building_id: ID of the building to permanently delete

        Returns:
            True if successfully deleted, False if building not found

        Raises:
            ValueError: If building has dependent records that prevent deletion
        """
        try:
            self.building_repository.hard_delete(building_id)
            return True
        except ValueError:
            # Re-raise ValueError to preserve specific constraint error messages
            raise
        except Exception:
            return False

    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """
        Add a job to a building.

        Args:
            building_id: ID of the building
            job_id: ID of the job to add

        Returns:
            True if successfully added, False if building or job not found

        Raises:
            ValueError: If the relationship already exists
        """
        return self.building_repository.add_job_to_building(building_id, job_id)

    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """
        Remove a job from a building.

        Args:
            building_id: ID of the building
            job_id: ID of the job to remove

        Returns:
            True if successfully removed, False if relationship not found
        """
        return self.building_repository.remove_job_from_building(building_id, job_id)

    def get_buildings_by_job_id(self, job_id: str) -> List[DomainBuildingResponseModel]:
        """
        Get all buildings associated with a specific job.

        Args:
            job_id: ID of the job to filter buildings by

        Returns:
            List of building domain models
        """
        return self.building_repository.get_buildings_by_job_id(job_id)
