from typing import Optional
from uuid import UUID

from app.application.dtos.generation_dtos import (
    ApplicationGenerationCreateRequestDto,
    ApplicationGenerationListRequestDto,
    ApplicationGenerationPaginationResponseDto,
    ApplicationGenerationResponseDto,
    ApplicationGenerationUpdateRequestDto,
)
from app.application.mappers.generation_mapper import GenerationMapper
from app.domain.services.generation_service_impl import (
    DomainGenerationServiceImpl,
)
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)


class ApplicationGenerationServiceInterface:
    """Interface for the generation service in the application layer"""

    def get_generation(
        self, generation_id: str
    ) -> Optional[ApplicationGenerationResponseDto]:
        """
        Get a generation by its ID.

        Args:
            generation_id: ID of the generation to retrieve

        Returns:
            Generation response DTO or None if not found
        """
        pass

    def get_generations_paginated(
        self,
        request: ApplicationGenerationListRequestDto
    ) -> ApplicationGenerationPaginationResponseDto:
        """
        Get paginated generations with optional filtering.

        Args:
            request: Request DTO containing pagination and filter parameters

        Returns:
            Paginated response with generation DTOs and metadata
        """
        pass

    def create_generation(
        self, generation: ApplicationGenerationCreateRequestDto
    ) -> ApplicationGenerationResponseDto:
        """
        Create a new generation.

        Args:
            generation: Generation create request DTO

        Returns:
            Generation response DTO with the created generation
        """
        pass

    def update_generation(
        self, generation_id: str, generation: ApplicationGenerationUpdateRequestDto
    ) -> Optional[ApplicationGenerationResponseDto]:
        """
        Update an existing generation.

        Args:
            generation_id: ID of the generation to update
            generation: Generation update request DTO

        Returns:
            Generation response DTO or None if generation not found
        """
        pass

    def delete_generation(self, generation_id: str) -> bool:
        """
        Delete a generation by its ID.

        Args:
            generation_id: ID of the generation to delete

        Returns:
            True if deletion was successful, False if generation not found
        """
        pass


class ApplicationGenerationServiceImpl(ApplicationGenerationServiceInterface):
    """Implementation of the generation application service interface."""

    def __init__(self, db_session=None):
        """Initialize the service with proper session management."""
        import logging
        logger = logging.getLogger(__name__)

        # Require db_session to prevent connection leaks
        if db_session is None:
            raise ValueError("db_session is required")

        self._db = db_session
        logger.debug("GenerationServiceImpl initialized with provided session")

        self.repository = GenerationRepositoryImpl(self._db)
        self.generation_service = DomainGenerationServiceImpl(self.repository)

    def get_generation(
        self, generation_id: str
    ) -> Optional[ApplicationGenerationResponseDto]:
        """
        Get a generation by its ID.

        Args:
            generation_id: ID of the generation to retrieve

        Returns:
            Generation response DTO or None if not found
        """
        try:
            # Try to parse as UUID, but handle properly if it fails
            try:
                uuid_obj = UUID(generation_id)
            except ValueError:
                # If it's not a valid UUID format, use the string directly
                uuid_obj = generation_id

            # Get generation from domain service
            domain_generation = self.generation_service.get_generation(uuid_obj)

            # Convert domain model to application DTO
            return GenerationMapper.to_application_generation_response_dto(domain_generation)
        except ValueError as e:
            # Log the error for debugging
            print(f"Error getting generation: {str(e)}")
            return None

    def get_generations_paginated(
        self,
        request: ApplicationGenerationListRequestDto
    ) -> ApplicationGenerationPaginationResponseDto:
        """
        Get paginated generations with optional filtering.

        Args:
            request: Request DTO containing pagination and filter parameters

        Returns:
            Paginated response with generation DTOs and metadata
        """
        # Extract pagination and filter parameters
        page = request.pagination.page
        count_per_page = request.pagination.countPerPage

        # Convert filter params to domain model if provided
        domain_filter = None
        if request.filter:
            domain_filter = GenerationMapper.to_domain_generation_filter_model(
                dto=request.filter
            )

        # Get total count for pagination metadata
        total_count = self.generation_service.count_generations(domain_filter)

        # Get paginated generations using efficient database-level pagination
        paginated_generations = self.repository.get_generations_paginated(
            filter_params=domain_filter,
            page=page,
            count_per_page=count_per_page
        )
        # Create paginated response
        return GenerationMapper.to_paginated_response(
            items=paginated_generations,
            page=page,
            count_per_page=count_per_page,
            total_count=total_count
        )

    def create_generation(
        self, generation: ApplicationGenerationCreateRequestDto
    ) -> ApplicationGenerationResponseDto:
        """
        Create a new generation.

        Args:
            generation: Generation create request DTO

        Returns:
            Generation response DTO with the created generation
        """
        # Convert DTO to domain model
        domain_generation = GenerationMapper.to_domain_generation_create_model(generation)

        # Create generation using domain service
        created_generation = self.generation_service.create_generation(domain_generation)

        # Return response DTO
        return GenerationMapper.to_application_generation_response_dto(created_generation)

    def update_generation(
        self, generation_id: str, generation: ApplicationGenerationUpdateRequestDto
    ) -> Optional[ApplicationGenerationResponseDto]:
        """
        Update an existing generation.

        Args:
            generation_id: ID of the generation to update
            generation: Generation update request DTO

        Returns:
            Generation response DTO or None if generation not found
        """
        try:
            # Try to parse as UUID, but handle properly if it fails
            try:
                uuid_obj = UUID(generation_id)
            except ValueError:
                # If it's not a valid UUID format, use the string directly
                uuid_obj = generation_id

            # Convert DTO to domain model
            domain_generation = GenerationMapper.to_domain_generation_update_model(generation)

            # Update generation using domain service
            updated_generation = self.generation_service.update_generation(
                uuid_obj, domain_generation
            )
            # Return response DTO
            return GenerationMapper.to_application_generation_response_dto(updated_generation)
        except ValueError as e:
            # Log the error for debugging
            print(f"Error updating generation: {str(e)}")
            return None

    def delete_generation(self, generation_id: str) -> bool:
        """
        Delete a generation by its ID.

        Args:
            generation_id: ID of the generation to delete

        Returns:
            True if deletion was successful, False if generation not found
        """
        try:
            # Try to parse as UUID, but handle properly if it fails
            try:
                uuid_obj = UUID(generation_id)
            except ValueError:
                # If it's not a valid UUID format, use the string directly
                uuid_obj = generation_id

            # Delete generation using domain service
            self.generation_service.delete_generation(uuid_obj)
            return True
        except ValueError as e:
            # Log the error for debugging
            print(f"Error deleting generation: {str(e)}")
            return False

    def soft_delete_generation(self, generation_id: str) -> bool:
        """
        Soft delete a generation by setting its deleted_at timestamp.

        Args:
            generation_id: ID of the generation to soft delete

        Returns:
            True if soft deletion was successful, False if generation not found

        Raises:
            ValueError: If there's a constraint error preventing deletion
        """
        try:
            # Try to parse as UUID, but handle properly if it fails
            try:
                uuid_obj = UUID(generation_id)
            except ValueError:
                # If it's not a valid UUID format, use the string directly
                uuid_obj = generation_id

            # Soft delete generation using domain service
            self.generation_service.soft_delete_generation(uuid_obj)
            return True
        except ValueError as e:
            # Check if the error is about not finding the generation
            if "not found" in str(e).lower():
                return False
            # Re-raise the exception for other errors (like constraints)
            raise
