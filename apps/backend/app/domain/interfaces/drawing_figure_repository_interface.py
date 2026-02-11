from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_figure_relations_models import (
    DomainDrawingFigureRelationsCreateModel,
    DomainDrawingFigureRelationsFilterModel,
    DomainDrawingFigureRelationsResponseModel,
    DomainDrawingFigureRelationsUpdateModel,
)


class DrawingFigureRepositoryInterface(ABC):
    """Interface for drawing figure relation repository"""

    @abstractmethod
    def get_by_id(self, drawing_figure_relation_id: str) -> Optional[DomainDrawingFigureRelationsResponseModel]:
        """Get drawing figure relation by ID"""
        pass

    @abstractmethod
    def get_paginated(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingFigureRelationsFilterModel] = None
    ) -> Tuple[List[DomainDrawingFigureRelationsResponseModel], int, int]:
        """
        Get drawing figure relations with pagination and optional filtering.
        Returns a tuple of (drawing figure relations as domain models, total count, total pages)
        """
        pass

    @abstractmethod
    def create(self, drawing_figure_relation_data: DomainDrawingFigureRelationsCreateModel) -> Optional[DomainDrawingFigureRelationsResponseModel]:
        """Create a new drawing figure relation"""
        pass

    @abstractmethod
    def update(self, drawing_figure_relation_data: DomainDrawingFigureRelationsUpdateModel) -> DomainDrawingFigureRelationsResponseModel:
        """Update an existing drawing figure relation"""
        pass

    @abstractmethod
    def delete(self, drawing_figure_relation_id: str) -> None:
        """Soft delete a drawing figure relation by ID"""
        pass
