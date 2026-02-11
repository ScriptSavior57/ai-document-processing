from typing import List, Optional, Tuple

from app.domain.models.building_models import (
    DomainBuildingCreateModel,
    DomainBuildingFilterModel,
    DomainBuildingPaginationModel,
    DomainBuildingResponseModel,
    DomainBuildingUpdateModel,
)


class DomainBuildingServiceInterface:
    def get_building(self, building_id: str) -> Optional[DomainBuildingResponseModel]:
        """Get a building by its ID with expanded data."""
        pass

    def get_buildings(self) -> List[DomainBuildingResponseModel]:
        """Get all buildings."""
        pass

    def get_buildings_paginated(
        self,
        pagination: DomainBuildingPaginationModel,
        filter_params: Optional[DomainBuildingFilterModel] = None,
        sortBy: Optional[List[str]] = None,
        deleted: bool = False,
        user_id: Optional[str] = None,
        user_role: Optional[str] = None
    ) -> Tuple[List[DomainBuildingResponseModel], DomainBuildingPaginationModel]:
        """
        Get buildings with pagination and optional filtering.
        Returns a tuple of (buildings, pagination_with_counts)
        """
        pass

    def create_building(
        self, building: DomainBuildingCreateModel
    ) -> DomainBuildingResponseModel:
        """Create a new building."""
        pass

    def update_building(
        self, building_id: str, building: DomainBuildingUpdateModel
    ) -> Optional[DomainBuildingResponseModel]:
        """Update an existing building."""
        pass

    def delete_building(self, building_id: str) -> bool:
        """Delete a building by its ID."""
        pass

    def add_job_to_building(self, building_id: str, job_id: str) -> bool:
        """Add a job to a building."""
        pass

    def remove_job_from_building(self, building_id: str, job_id: str) -> bool:
        """Remove a job from a building."""
        pass
