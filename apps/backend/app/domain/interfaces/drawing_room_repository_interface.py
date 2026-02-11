from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_room_models import (
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomFilterModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)


class DrawingRoomRepositoryInterface(ABC):
    """Interface for drawing room relation repository"""

    @abstractmethod
    def get_by_id(self, drawing_room_relation_id: str) -> Optional[DomainDrawingRoomResponseModel]:
        """Get drawing room relation by ID"""
        pass

    @abstractmethod
    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Get drawing room relations with pagination and optional filtering.
        Returns a tuple of (drawing room relations, total_count, total_pages)
        """
        pass

    @abstractmethod
    def get_with_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Get drawing room relations with expanded related data.
        Returns a tuple of (drawing room relations with relations, total_count, total_pages)
        """
        pass

    @abstractmethod
    def create(self, drawing_room_relation_data: DomainDrawingRoomCreateModel) -> DomainDrawingRoomResponseModel:
        """Create a new drawing room relation"""
        pass

    @abstractmethod
    def update(self, drawing_room_relation_data: DomainDrawingRoomUpdateModel) -> DomainDrawingRoomResponseModel:
        """Update an existing drawing room relation"""
        pass

    @abstractmethod
    def delete(self, drawing_room_relation_id: str) -> None:
        """Delete a drawing room relation by ID"""
        pass

    @abstractmethod
    def exists_by_drawing_and_room(self, drawing_id: str, room_id: str, exclude_id: Optional[str] = None) -> bool:
        """Check if a relation between drawing and room already exists"""
        pass
