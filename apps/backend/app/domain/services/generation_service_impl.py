"""Generation service implementation in the domain layer."""

import logging
from typing import List, Optional
from uuid import UUID

from app.domain.interfaces.generation_service_interface import (
    DomainGenerationServiceInterface,
)
from app.domain.models.generation_models import (
    DomainGenerationCreateModel,
    DomainGenerationFilterModel,
    DomainGenerationResponseModel,
    DomainGenerationUpdateModel,
)
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)

logger = logging.getLogger(__name__)


class DomainGenerationServiceImpl(DomainGenerationServiceInterface):
    """Implementation of the generation service in the domain layer."""

    def __init__(self, generation_repository: GenerationRepositoryImpl):
        self._repository = generation_repository

    def get_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> List[DomainGenerationResponseModel]:
        """Get all generations with optional filtering"""
        generations = self._repository.get_generations(filter_params)
        return generations

    def count_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> int:
        """Count generations with optional filtering"""
        return self._repository.count_generations(filter_params)

    def get_generation(
        self, generation_id: UUID
    ) -> DomainGenerationResponseModel:
        """Get a generation by ID"""
        generation = self._repository.get_generation(generation_id)
        if generation is None:
            raise ValueError("Generation not found")
        return generation

    def get_generation_by_job_id(
        self, job_id: UUID
    ) -> Optional[DomainGenerationResponseModel]:
        """Get the latest generation by job ID"""
        generation = self._repository.get_generation_by_job_id(job_id)
        return generation

    def get_generations_by_job_ids(
        self, job_ids: List[str]
    ) -> dict[str, Optional[DomainGenerationResponseModel]]:
        """Get generations for multiple job IDs in a single query"""
        generations = self._repository.get_generations_by_job_ids(job_ids)
        return generations

    def create_generation(
        self, payload: DomainGenerationCreateModel
    ) -> DomainGenerationResponseModel:
        """Create a new generation"""
        return self._repository.create_generation(payload)

    def update_generation(
        self, generation_id: UUID, payload: DomainGenerationUpdateModel
    ) -> DomainGenerationResponseModel:
        """Update an existing generation"""
        return self._repository.update_generation(generation_id, payload)

    def delete_generation(self, generation_id: UUID) -> None:
        """Delete a generation by ID"""
        self._repository.delete_generation(generation_id)

    def soft_delete_generation(self, generation_id: UUID) -> None:
        """
        Soft delete a generation by setting its deleted_at timestamp.

        Args:
            generation_id: ID of the generation to soft delete

        Raises:
            ValueError: If generation not found or has relationships that prevent deletion
        """
        self._repository.soft_delete_generation(generation_id)
