from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.floor_room_models import (
    DomainFloorRoomCreateModel,
    DomainFloorRoomFilterModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)


class FloorRoomRepositoryInterface(ABC):
    """Interface for floor room relation repository"""

    @abstractmethod
    def get_by_id(self, floor_room_relation_id: str) -> Optional[DomainFloorRoomResponseModel]:
        """Get floor room relation by ID"""
        pass

    @abstractmethod
    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorRoomFilterModel] = None
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Get floor room relations with pagination and optional filtering.
        Returns a tuple of (floor room relations, total_count, total_pages)
        """
        pass

    @abstractmethod
    def get_with_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorRoomFilterModel] = None
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Get floor room relations with expanded related data.
        Returns a tuple of (floor room relations with relations, total_count, total_pages)
        """
        pass

    @abstractmethod
    def create(self, floor_room_relation_data: DomainFloorRoomCreateModel) -> DomainFloorRoomResponseModel:
        """Create a new floor room relation"""
        pass

    @abstractmethod
    def update(self, floor_room_relation_data: DomainFloorRoomUpdateModel) -> DomainFloorRoomResponseModel:
        """Update an existing floor room relation"""
        pass

    @abstractmethod
    def delete(self, floor_room_relation_id: str) -> None:
        """Delete a floor room relation by ID"""
        pass

    @abstractmethod
    def exists_by_floor_and_room(self, floor_id: str, room_id: str, exclude_id: Optional[str] = None) -> bool:
        """Check if a relation between floor and room already exists"""
        pass
