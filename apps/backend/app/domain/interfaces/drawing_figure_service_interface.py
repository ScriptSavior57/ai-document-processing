from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_figure_relations_models import (
    DomainDrawingFigureRelationsCreateModel,
    DomainDrawingFigureRelationsFilterModel,
    DomainDrawingFigureRelationsResponseModel,
    DomainDrawingFigureRelationsUpdateModel,
)


class DrawingFigureServiceInterface(ABC):
    """Interface for drawing figure service operations"""

    @abstractmethod
    def get_drawing_figure_relation(
        self, id: str
    ) -> DomainDrawingFigureRelationsResponseModel:
        """Get a drawing figure relation by ID"""
        pass

    @abstractmethod
    def get_drawing_figure_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingFigureRelationsFilterModel] = None,
    ) -> Tuple[List[DomainDrawingFigureRelationsResponseModel], int, int]:
        """
        Get paginated drawing figure relations with optional filtering.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters

        Returns:
            Tuple of (list of drawing figure relation domain models, total count, total pages)
        """
        pass

    @abstractmethod
    def create_drawing_figure_relation(self, domain_create_model: DomainDrawingFigureRelationsCreateModel) -> DomainDrawingFigureRelationsResponseModel:
        """
        Create a new drawing figure relation.

        Args:
            domain_create_model: Domain model with creation data

        Returns:
            Created drawing figure relation as domain model
        """
        pass

    @abstractmethod
    def update_drawing_figure_relation(
        self,
        drawing_figure_relation_data: DomainDrawingFigureRelationsUpdateModel,
    ) -> DomainDrawingFigureRelationsResponseModel:
        """
        Update an existing drawing figure relation.

        Args:
            drawing_figure_relation_data: Domain model with update data

        Returns:
            Updated drawing figure relation as domain model
        """
        pass

    @abstractmethod
    def delete_drawing_figure_relation(self, id: str) -> None:
        """
        Delete a drawing figure relation by ID.

        Args:
            id: ID of the drawing figure relation to delete
        """
        pass
