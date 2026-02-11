from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.application.dtos.base_response import ApplicationPaginationMetaDto
from app.application.dtos.floor_dtos import (
    ApplicationFloorCreateRequestDto,
    ApplicationFloorExpandedResponseDto,
    ApplicationFloorExportResponseDto,
    ApplicationFloorListRequestDto,
    ApplicationFloorPaginatedResponseDto,
    ApplicationFloorResponseDto,
    ApplicationFloorUpdateRequestDto,
)
from app.application.dtos.job_dtos import ApplicationJobSimpleResponseDto
from app.application.mappers.floor_mapper import FloorMapper
from app.domain.interfaces.floor.floor_repository_interface import (
    FloorRepositoryInterface,
)
from app.domain.services.file_service_impl import DomainFileServiceImpl
from app.domain.services.floor_service_impl import DomainFloorServiceImpl
from app.domain.services.generation_service_impl import (
    DomainGenerationServiceImpl,
)
from app.domain.services.job_service_impl import DomainJobServiceImpl
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)
from app.infrastructure.repositories.file_repository_impl import (
    FileRepositoryImpl,
)
from app.infrastructure.repositories.floor_repository_impl import FloorRepositoryImpl
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import (
    JobRepositoryImpl,
)


class ApplicationFloorServiceInterface:
    def get_floor(self, floor_id: str) -> ApplicationFloorResponseDto:
        """Get a floor by id."""
        pass

    def get_floor_expanded(self, floor_id: str) -> ApplicationFloorExpandedResponseDto:
        """Get a floor with expanded data including relationships."""
        pass

    def get_floors(
        self, request: Optional[ApplicationFloorListRequestDto] = None
    ) -> ApplicationFloorPaginatedResponseDto:
        """Get a list of floors with pagination and filtering."""
        pass

    def create_floor(
        self, floor: ApplicationFloorCreateRequestDto
    ) -> ApplicationFloorResponseDto:
        """Create a new floor."""
        pass

    def update_floor(
        self, floor_id: str, floor: ApplicationFloorUpdateRequestDto
    ) -> ApplicationFloorResponseDto:
        """Update an existing floor."""
        pass

    def soft_delete_floor(self, floor_id: str) -> None:
        """
        Soft delete a floor by setting the deleted_at timestamp.

        Args:
            floor_id: The ID of the floor to soft delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be soft deleted
        """
        pass

    def permanently_delete_floor(self, floor_id: str) -> None:
        """
        Permanently delete a floor from the database.

        Args:
            floor_id: The ID of the floor to permanently delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be permanently deleted
        """
        pass

    def delete_floor(self, floor_id: str) -> None:
        """
        Delete a floor (soft delete).

        This is maintained for backwards compatibility.
        Use soft_delete_floor() for clarity.

        Args:
            floor_id: The ID of the floor to delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be deleted
        """
        pass


class ApplicationFloorService(ApplicationFloorServiceInterface):
    """Application service for floor operations."""

    def __init__(
        self, floor_repository: FloorRepositoryInterface = None, db_session: Session = None
    ):
        if floor_repository and db_session:
            # Legacy constructor support
            self._floor_repository = floor_repository
            self._db_session = db_session
            self._owns_session = False
        elif db_session:
            # Create the service chain with injected session
            self._floor_repository = FloorRepositoryImpl(db_session)
            self._db_session = db_session
            self._owns_session = False
        else:
            # Require db_session to prevent connection leaks
            raise ValueError("db_session is required")

        # Initialize related services with the same session
        job_repository = JobRepositoryImpl(self._db_session)
        building_repository = BuildingRepositoryImpl(self._db_session)
        self._job_service = DomainJobServiceImpl(
            job_repository,
            building_repository=building_repository,
        )
        file_repository = FileRepositoryImpl(self._db_session)
        self._file_service = DomainFileServiceImpl(file_repository)
        generation_repository = GenerationRepositoryImpl(self._db_session)
        self._generation_service = DomainGenerationServiceImpl(generation_repository)

        # Initialize domain floor service for export functionality
        self._floor_service = DomainFloorServiceImpl(self._floor_repository)

    def get_floor(self, floor_id: str) -> ApplicationFloorResponseDto:
        """Get a floor by id."""
        domain_floor = self._floor_repository.get_by_id(floor_id)
        if not domain_floor:
            raise ValueError(f"Floor with id {floor_id} not found")

        return FloorMapper.to_application_floor_response_dto(domain_floor)

    def get_floor_expanded(self, floor_id: str) -> ApplicationFloorExpandedResponseDto:
        """Get a floor with expanded data including relationships."""
        domain_floor = self._floor_repository.get_by_id(floor_id)

        if not domain_floor:
            raise ValueError(f"Floor with id {floor_id} not found")

        job = self._job_service.get_job(domain_floor.job_id)
        if not job:
            raise ValueError(f"Job with id {domain_floor.job_id} not found")

        # file = await self._file_service.get_file(domain_floor.file_id)
        # if not file:
        #     raise ValueError(f"File with id {domain_floor.file_id} not found")

        # generation = self._generation_service.get_generation(domain_floor.generation_id)
        # if not generation:
        #     raise ValueError(f"Generation with id {domain_floor.generation_id} not found")

        # Return expanded DTO with related entities
        return FloorMapper.to_floor_expanded_response_dto(
            model=domain_floor,
            # file=FileSimpleResponseDto(id=file.id, fileName=file.file_name),
            job=ApplicationJobSimpleResponseDto(id=job.id, name=job.name),
        )

    def _batch_fetch_projects(self, job_ids):
        """Batch fetch jobs to avoid N+1 query problem."""
        if not job_ids:
            return {}

        # Remove duplicates while preserving order
        unique_job_ids = list(dict.fromkeys(job_ids))

        try:
            # Batch fetch jobs
            projects_map = {}
            for job_id in unique_job_ids:
                try:
                    project_data = self._job_service.get_job(job_id)
                    if project_data:
                        projects_map[job_id] = project_data
                except Exception:
                    # Skip failed jobs but continue processing
                    pass

            return projects_map
        except Exception:
            # If batch fetching fails, return empty dict to avoid breaking the entire operation
            return {}

    def get_floors(
        self, request: Optional[ApplicationFloorListRequestDto] = None
    ) -> ApplicationFloorPaginatedResponseDto:
        """Get a list of floors with pagination and filtering."""
        import logging
        logger = logging.getLogger(__name__)

        # Default request if none provided
        if request is None:
            request = ApplicationFloorListRequestDto()

        # Get pagination parameters
        page = request.page
        count_per_page = request.countPerPage

        # Convert application filter to domain filter
        domain_filter = None
        if request.filter:
            domain_filter = FloorMapper.to_domain_floor_filter_model(request.filter)

        try:
            # Call repository with explicit try/catch to identify any repository issues
            logger.info(f"Retrieving floors with page={page}, count_per_page={count_per_page}")
            floors, total_count = self._floor_repository.get_list(
                page=page,
                count_per_page=count_per_page,
                filter_params=domain_filter,
            )

            logger.info(f"Retrieved {len(floors)} floors, total count: {total_count}")

            # Calculate total pages
            total_pages = (total_count + count_per_page - 1) // count_per_page if count_per_page > 0 else 0

            # Convert domain models to DTOs with batch loading for jobs
            floor_dtos = []

            # Always return basic floor DTOs (expand parameter is ignored for consistency)
            # The expand parameter is kept in the API for backward compatibility but no longer affects logic
            for floor in floors:
                floor_dto = FloorMapper.to_floor_expanded_response_dto(floor)
                floor_dtos.append(floor_dto)

            # Create metadata
            meta = ApplicationPaginationMetaDto(
                page=page,
                countPerPage=count_per_page,
                totalPages=total_pages,
                totalCount=total_count
            )

            # Create and return the response
            response = ApplicationFloorPaginatedResponseDto(
                meta=meta,
                items=floor_dtos
            )

            return response

        except Exception as e:
            # Log the error for debugging
            logger.error(f"Error in get_floors: {str(e)}", exc_info=True)
            raise ValueError(f"Error retrieving floors: {str(e)}")

    def create_floor(
        self, floor: ApplicationFloorCreateRequestDto
    ) -> ApplicationFloorResponseDto:
        """Create a new floor."""
        # Convert application DTO to domain model
        domain_floor = FloorMapper.to_domain_floor_create_model(floor)

        # Call repository
        created_floor = self._floor_repository.create(domain_floor)

        # Convert result back to application DTO
        return FloorMapper.to_application_floor_response_dto(created_floor)

    def update_floor(
        self, floor_id: str, floor: ApplicationFloorUpdateRequestDto
    ) -> ApplicationFloorResponseDto:
        """Update an existing floor."""
        # Convert application DTO to domain model
        domain_floor = FloorMapper.to_domain_floor_update_model(floor_id, floor)

        # Call repository
        updated_floor = self._floor_repository.update(floor_id, domain_floor)

        if not updated_floor:
            raise ValueError(
                f"Floor with id {floor_id} not found or could not be updated"
            )

        # Convert result back to application DTO
        return FloorMapper.to_application_floor_response_dto(updated_floor)

    def permanently_delete_floor(self, floor_id: str) -> None:
        """
        Permanently delete a floor from the database.

        Args:
            floor_id: The ID of the floor to permanently delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be permanently deleted
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # First check if the floor exists
            floor = self._floor_repository.get_by_id(floor_id)
            if not floor:
                logger.warning(f"Attempted to permanently delete non-existent floor: {floor_id}")
                raise ValueError(f"Floor with ID {floor_id} not found")

            # Attempt to delete the floor (hard delete)
            success = self._floor_repository.delete(floor_id)
            if not success:
                logger.error(f"Failed to permanently delete floor: {floor_id}")
                raise ValueError(f"Failed to permanently delete floor with ID {floor_id}")
        except ValueError as e:
            # Re-raise ValueError with the original message to preserve specific constraint errors
            raise ValueError(str(e))
        except Exception as e:
            # Log unexpected errors
            logger.error(f"Unexpected error deleting floor {floor_id}: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to delete floor: {str(e)}")

    def soft_delete_floor(self, floor_id: str) -> None:
        """
        Soft delete a floor by setting the deleted_at timestamp.

        Args:
            floor_id: The ID of the floor to soft delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be soft deleted
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # First check if the floor exists
            floor = self._floor_repository.get_by_id(floor_id)
            if not floor:
                logger.warning(f"Attempted to soft delete non-existent floor: {floor_id}")
                raise ValueError(f"Floor with ID {floor_id} not found")

            # Attempt to soft delete the floor
            success = self._floor_repository.soft_delete(floor_id)
            if not success:
                logger.error(f"Failed to soft delete floor: {floor_id}")
                raise ValueError(f"Failed to soft delete floor with ID {floor_id}")
        except ValueError as e:
            # Re-raise ValueError with the original message to preserve specific constraint errors
            raise ValueError(str(e))
        except Exception as e:
            # Log unexpected errors
            logger.error(f"Unexpected error soft deleting floor {floor_id}: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to soft delete floor: {str(e)}")

    def delete_floor(self, floor_id: str) -> None:
        """
        Delete a floor (soft delete).

        This is maintained for backwards compatibility.
        Use soft_delete_floor() for clarity.

        Args:
            floor_id: The ID of the floor to delete

        Raises:
            ValueError: If the floor doesn't exist or couldn't be deleted
        """
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Attempt to soft delete the floor (changed from hard delete)
            success = self._floor_repository.soft_delete(floor_id)
            if not success:
                logger.error(f"Failed to delete floor: {floor_id}")
                raise ValueError(f"Failed to delete floor with ID {floor_id}")
        except ValueError as e:
            # Re-raise ValueError with the original message to preserve specific constraint errors
            raise ValueError(str(e))
        except Exception as e:
            # Log unexpected errors
            logger.error(f"Unexpected error deleting floor {floor_id}: {str(e)}", exc_info=True)
            raise ValueError(f"Failed to delete floor: {str(e)}")

    def export_floors_by_job_id(self, job_id: str) -> ApplicationFloorExportResponseDto:
        """Export all floors for a specific job"""
        # Get floors from domain service
        floors = self._floor_service.export_floors_by_job_id(job_id)

        # Convert to application DTOs
        floor_dtos = []
        for floor in floors:
            dto = FloorMapper.to_application_floor_response_dto(floor)
            floor_dtos.append(dto)

        # Create export response
        return ApplicationFloorExportResponseDto(
            job_id=job_id,
            total_count=len(floor_dtos),
            floors=floor_dtos,
            exported_at=datetime.now()
        )
