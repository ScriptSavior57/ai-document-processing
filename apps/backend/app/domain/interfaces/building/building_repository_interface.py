from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.building_models import (
    DomainBuildingCreateModel,
    DomainBuildingFilterModel,
    DomainBuildingPaginationModel,
    DomainBuildingResponseModel,
    DomainBuildingUpdateModel,
)


class BuildingRepositoryInterface(ABC):
    """Interface for building repository implementations."""

    @abstractmethod
    def get_by_id(self, building_id: str) -> Optional[DomainBuildingResponseModel]:
        """Get a building by its ID."""
        pass

    @abstractmethod
    def get_all(self) -> List[DomainBuildingResponseModel]:
        """Get all buildings."""
        pass

    @abstractmethod
    def get_paginated(
        self,
        pagination: DomainBuildingPaginationModel,
        filter_params: Optional[DomainBuildingFilterModel] = None,
        sortBy: Optional[List[str]] = None,
        deleted: bool = False,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None
    ) -> Tuple[List[DomainBuildingResponseModel], int]:
        """
        Get buildings with pagination and optional filtering.
        Returns a tuple of (buildings, total_count)
        """
        pass

    @abstractmethod
    def create(self, building_data: DomainBuildingCreateModel) -> DomainBuildingResponseModel:
        """Create a new building."""
        pass

    @abstractmethod
    def update(self, building_data: DomainBuildingUpdateModel) -> DomainBuildingResponseModel:
        """Update an existing building."""
        pass

    @abstractmethod
    def delete(self, building_id: str) -> None:
        """Soft delete a building by its ID."""
        pass

    @abstractmethod
    def hard_delete(self, building_id: str) -> None:
        """Hard delete a building by its ID."""
        pass

    @abstractmethod
    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """Add a job to a building."""
        pass

    @abstractmethod
    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """Remove a job from a building."""
        pass
