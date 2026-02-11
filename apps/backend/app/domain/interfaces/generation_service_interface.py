from typing import List, Optional
from uuid import UUID

from app.domain.models.generation_models import (
    DomainGenerationCreateModel,
    DomainGenerationFilterModel,
    DomainGenerationResponseModel,
    DomainGenerationUpdateModel,
)


class DomainGenerationServiceInterface:
    """Interface for the generation service in the domain layer"""

    def get_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> List[DomainGenerationResponseModel]:
        """Get all generations with optional filtering"""
        pass

    def count_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> int:
        """Count generations with optional filtering"""
        pass

    def get_generation(
        self, generation_id: UUID
    ) -> DomainGenerationResponseModel:
        """Get a generation by ID"""
        pass

    def get_generation_by_job_id(
        self, job_id: UUID
    ) -> Optional[DomainGenerationResponseModel]:
        """Get the latest generation by job ID"""
        pass

    def get_generations_by_job_ids(
        self, job_ids: List[str]
    ) -> dict[str, Optional[DomainGenerationResponseModel]]:
        """Get generations for multiple job IDs in a single query"""
        pass

    def create_generation(
        self, generation: DomainGenerationCreateModel
    ) -> DomainGenerationResponseModel:
        """Create a new generation"""
        pass

    def update_generation(
        self, generation_id: UUID, generation: DomainGenerationUpdateModel
    ) -> DomainGenerationResponseModel:
        """Update an existing generation"""
        pass

    def delete_generation(self, generation_id: UUID) -> None:
        """Delete a generation by ID"""
        pass
