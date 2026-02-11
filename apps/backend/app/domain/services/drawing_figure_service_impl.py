"""Drawing Figure Relation service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.drawing_figure_repository_interface import (
    DrawingFigureRepositoryInterface,
)
from app.domain.interfaces.drawing_figure_service_interface import (
    DrawingFigureServiceInterface,
)
from app.domain.models.drawing_figure_relations_models import (
    DomainDrawingFigureRelationsCreateModel,
    DomainDrawingFigureRelationsFilterModel,
    DomainDrawingFigureRelationsResponseModel,
    DomainDrawingFigureRelationsUpdateModel,
)

logger = logging.getLogger(__name__)

class DomainDrawingFigureServiceImpl(DrawingFigureServiceInterface):
    """Implementation of the Drawing Figure Relation service in the domain layer."""

    def __init__(
        self,
        drawing_figure_repository: DrawingFigureRepositoryInterface,
    ):
        self._drawing_figure_repository = drawing_figure_repository

    def get_drawing_figure_relation(
        self, id: str
    ) -> DomainDrawingFigureRelationsResponseModel:
        """
        Retrieve a single drawing figure relation by its ID.

        Args:
            id: The ID of the drawing figure relation to retrieve.

        Returns:
            DomainDrawingFigureRelationsResponseModel: The drawing figure relation domain model.

        Raises:
            ValueError: If the drawing figure relation is not found.
        """
        drawing_figure_relation = self._drawing_figure_repository.get_by_id(
            drawing_figure_relation_id=id,
        )
        if drawing_figure_relation is None:
            raise ValueError("Drawing Figure Relation not found")

        return drawing_figure_relation

    def get_drawing_figure_relations(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingFigureRelationsFilterModel] = None, fetchAll: bool = False
    ) -> Tuple[List[DomainDrawingFigureRelationsResponseModel], int, int]:
        """
        Get paginated Drawing Figure Relations.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (list of Drawing Figure Relation domain models, total count, total pages)

        Raises:
            ValueError: If Drawing Figure Relations not found
        """
        relations, total_count, total_pages = self._drawing_figure_repository.get_paginated(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params,
            fetchAll=fetchAll
        )

        if relations is None:
            raise ValueError("Drawing Figure Relations not found")

        return relations, total_count, total_pages

    def create_drawing_figure_relation(
        self, drawing_figure_relation_data: DomainDrawingFigureRelationsCreateModel
    ) -> DomainDrawingFigureRelationsResponseModel:
        """
        Create a new Drawing Figure Relation.

        Args:
            drawing_figure_relation_data: Domain model with Drawing Figure Relation creation data

        Returns:
            Created Drawing Figure Relation as domain model
        """
        return self._drawing_figure_repository.create(drawing_figure_relation_data)

    def update_drawing_figure_relation(
        self, drawing_figure_relation_data: DomainDrawingFigureRelationsUpdateModel
    ) -> DomainDrawingFigureRelationsResponseModel:
        """
        Update an existing Drawing Figure Relation.

        Args:
            drawing_figure_relation_data: Domain model with Drawing Figure Relation update data

        Returns:
            Updated Drawing Figure Relation as domain model

        Raises:
            ValueError: If Drawing Figure Relation not found
        """
        # First check if Drawing Figure Relation exists
        drawing_figure_relation = self._drawing_figure_repository.get_by_id(drawing_figure_relation_data.id)
        if drawing_figure_relation is None:
            raise ValueError(f"Drawing Figure Relation with ID {drawing_figure_relation_data.id} not found")

        return self._drawing_figure_repository.update(drawing_figure_relation_data)

    def delete_drawing_figure_relation(self, id: str) -> None:
        """
        Delete a Drawing Figure Relation by ID (soft delete).

        Args:
            id: ID of the Drawing Figure Relation to delete

        Raises:
            ValueError: If Drawing Figure Relation not found
        """
        # First check if Drawing Figure Relation exists
        drawing_figure_relation = self._drawing_figure_repository.get_by_id(id)
        if drawing_figure_relation is None:
            raise ValueError(f"Drawing Figure Relation with ID {id} not found")

        return self._drawing_figure_repository.delete(id)
