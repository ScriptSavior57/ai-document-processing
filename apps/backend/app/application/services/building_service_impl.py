import logging
from typing import List, Optional

from sqlalchemy.orm import Session

from app.application.dtos.building_dtos import (
    ApplicationBuildingCreateRequestDto,
    ApplicationBuildingExpandResponseDto,
    ApplicationBuildingListRequestDto,
    ApplicationBuildingPaginatedResponseDto,
    ApplicationBuildingUpdateRequestDto,
)
from app.application.mappers.building_mapper import BuildingMapper
from app.domain.services.building_service_impl import (
    BuildingServiceImpl as DomainBuildingServiceImpl,
)
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)

logger = logging.getLogger(__name__)


class ApplicationBuildingServiceInterface:
    def get_building(
        self, building_id: str
    ) -> Optional[ApplicationBuildingExpandResponseDto]:
        """Get a building by its ID with expanded related data."""
        pass

    def get_buildings(self) -> List[ApplicationBuildingExpandResponseDto]:
        """Get all buildings with expanded data (without pagination)."""
        pass

    def get_buildings_paginated(
        self, request: ApplicationBuildingListRequestDto, expand: bool = False, deleted: bool = False
    ) -> ApplicationBuildingPaginatedResponseDto:
        """
        Get paginated buildings with optional filtering.

        Uses standardized pagination structure with metadata.
        """
        pass

    def create_building(
        self, building: ApplicationBuildingCreateRequestDto
    ) -> ApplicationBuildingExpandResponseDto:
        """Create a new building with optional job associations."""
        pass

    def update_building(
        self, building_id: str, building: ApplicationBuildingUpdateRequestDto
    ) -> Optional[ApplicationBuildingExpandResponseDto]:
        """
        Update an existing building.

        Can update basic building properties and job associations.
        Returns None if building not found.
        """
        pass

    def delete_building(self, building_id: str) -> bool:
        """
        Delete a building by its ID.

        Returns True if deletion was successful, False if building not found.
        """
        pass

    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """
        Add a job to a building.

        Returns True if association was created, False if building or job not found.
        """
        pass

    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """
        Remove a job from a building.

        Returns True if association was removed, False if association not found.
        """
        pass


class ApplicationBuildingServiceImpl(ApplicationBuildingServiceInterface):
    """Implementation of the building application service interface."""

    def __init__(self, db_session: Optional[Session] = None):
        """Initialize with domain service."""
        # Require db_session to prevent connection leaks
        if db_session is None:
            raise ValueError("db_session is required")

        logger.debug("Creating DomainBuildingServiceImpl with provided session & repository")
        # Create repository with the provided session and inject explicitly
        building_repository = BuildingRepositoryImpl(db_session)
        self.building_service = DomainBuildingServiceImpl(
            building_repository=building_repository,
            db_session=db_session,
        )

    def get_building(
        self, building_id: str
    ) -> Optional[ApplicationBuildingExpandResponseDto]:
        """
        Get a building by its ID with expanded data.

        Args:
            building_id: The ID of the building to retrieve

        Returns:
            Expanded building response DTO or None if not found
        """
        # Get building from domain service (returns domain model)
        building = self.building_service.get_building(building_id)
        if not building:
            return None

        # Convert domain model to expanded DTO using static method
        return BuildingMapper.to_application_building_expand_response_dto(building)

    def get_buildings(self) -> List[ApplicationBuildingExpandResponseDto]:
        """
        Get all buildings with expanded data.

        Returns:
            List of expanded building response DTOs
        """
        # Get buildings from domain service (returns domain models)
        buildings = self.building_service.get_buildings()

        # Convert domain models to expanded DTOs using static method
        return [
            BuildingMapper.to_application_building_expand_response_dto(building)
            for building in buildings
        ]

    def get_buildings_paginated(
        self, request: ApplicationBuildingListRequestDto, expand: bool = False, deleted: bool = False, user_id: Optional[str] = None, user_role: Optional[str] = None
    ) -> ApplicationBuildingPaginatedResponseDto:
        """
        Get paginated buildings with optional filtering.

        Args:
            request: Request DTO containing pagination and filter parameters
            expand: Whether to include expanded data with related entities
            deleted: Whether to include soft-deleted buildings
            user_id: Filter buildings by user's job associations
            user_role: User role for permission-based filtering

        Returns:
            Paginated response with building DTOs and metadata
        """
        # Create domain pagination model
        pagination = BuildingMapper.to_domain_building_pagination_model(
            page=request.pagination.page,
            count_per_page=request.pagination.countPerPage,
        )

        # Create domain filter model if filter provided
        filter_params = None
        if request.filter:
            filter_params = BuildingMapper.to_domain_building_filter_model(
                name=request.filter.name,
                job_id=request.filter.jobId,
            )

        # Get paginated buildings from domain service
        buildings, updated_pagination = self.building_service.get_buildings_paginated(
            pagination, filter_params, [request.sortBy] if request.sortBy else None, deleted, user_id, user_role
        )

        # Return mapped paginated response using static method
        return BuildingMapper.to_paginated_response(buildings, updated_pagination, expand)

    def create_building(
        self, building: ApplicationBuildingCreateRequestDto
    ) -> ApplicationBuildingExpandResponseDto:
        """
        Create a new building.

        Args:
            building: Building create request DTO

        Returns:
            Expanded building response DTO with the created building
        """
        # Convert DTO to domain model using static method
        domain_building = BuildingMapper.to_domain_building_create_model(building)

        # Create building using domain service
        created = self.building_service.create_building(domain_building)

        # Add jobs if specified (optional)
        if building.jobIds and len(building.jobIds) > 0:
            for job_id in building.jobIds:
                self.building_service.add_job_to_building(created.id, job_id)

        # Fetch the building again to get the updated relationships
        updated_building = self.building_service.get_building(created.id)

        # Convert domain model to expanded DTO using static method
        return BuildingMapper.to_application_building_expand_response_dto(updated_building)

    def update_building(
        self, building_id: str, building: ApplicationBuildingUpdateRequestDto
    ) -> Optional[ApplicationBuildingExpandResponseDto]:
        """
        Update an existing building.

        Args:
            building_id: ID of the building to update
            building: Building update request DTO

        Returns:
            Expanded building response DTO or None if building not found
        """
        # Convert DTO to domain model using static method
        domain_building = BuildingMapper.to_domain_building_update_model(building_id, building)

        # Update building basic properties using domain service
        updated = self.building_service.update_building(building_id, domain_building)
        if not updated:
            return None

        # Update job associations if provided (optional)
        # Only update job relations if jobIds is explicitly provided
        if building.jobIds is not None:
            # First, get current building with jobs
            current = self.building_service.get_building(building_id)
            current_job_ids = (
                [p.get("id", "") for p in current.jobs] if current.jobs else []
            )

            # Remove jobs that are no longer associated
            for job_id in current_job_ids:
                if job_id not in building.jobIds:
                    self.building_service.remove_job_from_building(
                        building_id, job_id
                    )

            # Add new jobs
            for job_id in building.jobIds:
                if job_id not in current_job_ids:
                    self.building_service.add_job_to_building(
                        building_id, job_id
                    )

        # Fetch the building again to get the updated relationships
        updated_building = self.building_service.get_building(building_id)

        # Convert domain model to expanded DTO using static method
        return BuildingMapper.to_application_building_expand_response_dto(updated_building)

    def delete_building(self, building_id: str) -> bool:
        """
        Delete a building by its ID.

        Args:
            building_id: ID of the building to delete

        Returns:
            True if deletion was successful, False if building not found
        """
        return self.building_service.delete_building(building_id)

    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """
        Add a job to a building.

        Args:
            building_id: ID of the building
            job_id: ID of the job to add

        Returns:
            True if association was created, False if building or job not found
        """
        return self.building_service.add_job_to_building(building_id, job_id)

    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """
        Remove a job from a building.

        Args:
            building_id: ID of the building
            job_id: ID of the job to remove

        Returns:
            True if association was removed, False if association not found
        """
        return self.building_service.remove_job_from_building(
            building_id, job_id
        )

    def soft_delete_building(self, building_id: str) -> bool:
        """
        Soft delete a building by setting its deleted_at timestamp.
        Automatically cascades to related drawings through jobs.

        Args:
            building_id: ID of the building to soft delete

        Returns:
            True if soft deletion was successful, False if building not found
        """
        try:
            return self.building_service.soft_delete_building(building_id)
        except ValueError:
            return False

    def hard_delete_building(self, building_id: str) -> bool:
        """
        Hard delete a building by permanently removing it from the database.

        Args:
            building_id: ID of the building to permanently delete

        Returns:
            True if hard deletion was successful, False if building not found

        Raises:
            ValueError: If building has dependent records that prevent deletion
        """
        try:
            return self.building_service.hard_delete_building(building_id)
        except ValueError:
            # Re-raise ValueError to preserve specific constraint error messages
            raise
