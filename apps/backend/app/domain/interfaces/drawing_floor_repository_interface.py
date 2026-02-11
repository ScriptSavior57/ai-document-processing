from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)


class DrawingFloorRepositoryInterface(ABC):
    """Interface for drawing floor relation repository"""

    @abstractmethod
    def get_by_id(self, drawing_floor_relation_id: str) -> Optional[DomainDrawingFloorResponseModel]:
        """Get drawing floor relation by ID"""
        pass

    @abstractmethod
    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingFloorFilterModel] = None,
        fetchAll: bool = False
    ) -> Tuple[List[DomainDrawingFloorResponseModel], int, int]:
        """
        Get drawing floor relations with pagination and optional filtering.
        Returns a tuple of (drawing floor relations, total_count, total_pages)
        """
        pass

    # Removed get_with_relations method as expand functionality is no longer used

    @abstractmethod
    def create(self, drawing_floor_relation_data: DomainDrawingFloorCreateModel) -> DomainDrawingFloorResponseModel:
        """Create a new drawing floor relation"""
        pass

    @abstractmethod
    def update(self, drawing_floor_relation_data: DomainDrawingFloorUpdateModel) -> DomainDrawingFloorResponseModel:
        """Update an existing drawing floor relation"""
        pass

    @abstractmethod
    def delete(self, drawing_floor_relation_id: str) -> None:
        """Delete a drawing floor relation by ID"""
        pass

    @abstractmethod
    def exists_by_drawing_and_floor(self, drawing_id: str, floor_id: str, exclude_id: Optional[str] = None) -> bool:
        """Check if a relation between drawing and floor already exists"""
        pass
