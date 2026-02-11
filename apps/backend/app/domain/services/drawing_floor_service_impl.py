"""Drawing Floor Relation service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.drawing_floor_repository_interface import (
    DrawingFloorRepositoryInterface,
)
from app.domain.interfaces.drawing_floor_service_interface import (
    DrawingFloorServiceInterface,
)
from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainDrawingFloorServiceImpl(DrawingFloorServiceInterface):
    """Implementation of the Drawing Floor Relation service in the domain layer."""

    def __init__(
        self,
        drawing_floor_repository: DrawingFloorRepositoryInterface,
    ):
        self._drawing_floor_repository = drawing_floor_repository

    def get_drawing_floor_relation(
        self, id: str
    ) -> DomainDrawingFloorResponseModel:
        """
        Retrieve a single drawing floor relation by its ID.

        Args:
            id: The ID of the drawing floor relation to retrieve.

        Returns:
            DomainDrawingFloorResponseModel: The drawing floor relation domain model.

        Raises:
            ValueError: If the drawing floor relation is not found.
        """
        drawing_floor_relation = self._drawing_floor_repository.get_by_id(
            drawing_floor_relation_id=id,
        )
        if drawing_floor_relation is None:
            raise ValueError("Drawing Floor Relation not found")

        return drawing_floor_relation

    def get_drawing_floor_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingFloorFilterModel] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainDrawingFloorResponseModel], int, int]:
        """
        Get paginated Drawing Floor Relations.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters
            expand: Whether to include related entities
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (list of Drawing Floor Relation domain models, total count, total pages)

        Raises:
            ValueError: If Drawing Floor Relations not found
        """
        # Always use basic pagination (expand parameter is ignored for consistency)
        # The expand parameter is kept in the API for backward compatibility but no longer affects logic
        relations, total_count, total_pages = self._drawing_floor_repository.get_paginated(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params,
            fetchAll=fetchAll,
        )

        if relations is None:
            raise ValueError("Drawing Floor Relations not found")

        return relations, total_count, total_pages

    def create_drawing_floor_relation(
        self, drawing_floor_relation_data: DomainDrawingFloorCreateModel
    ) -> DomainDrawingFloorResponseModel:
        """
        Create a new Drawing Floor Relation.

        Args:
            drawing_floor_relation_data: Domain model with Drawing Floor Relation creation data

        Returns:
            Created Drawing Floor Relation as domain model

        Raises:
            ValueError: If relation already exists
        """
        # Check if relation already exists
        if self._drawing_floor_repository.exists_by_drawing_and_floor(
            drawing_floor_relation_data.drawing_id,
            drawing_floor_relation_data.floor_id
        ):
            raise ValueError(
                f"Relation between drawing {drawing_floor_relation_data.drawing_id} "
                f"and floor {drawing_floor_relation_data.floor_id} already exists"
            )

        return self._drawing_floor_repository.create(drawing_floor_relation_data)

    def update_drawing_floor_relation(
        self, drawing_floor_relation_data: DomainDrawingFloorUpdateModel
    ) -> DomainDrawingFloorResponseModel:
        """
        Update an existing Drawing Floor Relation.

        Args:
            drawing_floor_relation_data: Domain model with Drawing Floor Relation update data

        Returns:
            Updated Drawing Floor Relation as domain model

        Raises:
            ValueError: If Drawing Floor Relation not found or relation already exists
        """
        # First check if Drawing Floor Relation exists
        drawing_floor_relation = self._drawing_floor_repository.get_by_id(drawing_floor_relation_data.id)
        if drawing_floor_relation is None:
            raise ValueError(f"Drawing Floor Relation with ID {drawing_floor_relation_data.id} not found")

        # Check if new relation would create a duplicate (only if both IDs are being updated)
        if drawing_floor_relation_data.drawing_id is not None or drawing_floor_relation_data.floor_id is not None:
            new_drawing_id = drawing_floor_relation_data.drawing_id or drawing_floor_relation.drawing_id
            new_floor_id = drawing_floor_relation_data.floor_id or drawing_floor_relation.floor_id

            if self._drawing_floor_repository.exists_by_drawing_and_floor(
                new_drawing_id,
                new_floor_id,
                exclude_id=drawing_floor_relation_data.id
            ):
                raise ValueError(
                    f"Relation between drawing {new_drawing_id} and floor {new_floor_id} already exists"
                )

        return self._drawing_floor_repository.update(drawing_floor_relation_data)

    def delete_drawing_floor_relation(self, id: str) -> None:
        """
        Delete a Drawing Floor Relation by ID.

        Args:
            id: ID of the Drawing Floor Relation to delete

        Raises:
            ValueError: If Drawing Floor Relation not found
        """
        # First check if Drawing Floor Relation exists
        drawing_floor_relation = self._drawing_floor_repository.get_by_id(id)
        if drawing_floor_relation is None:
            raise ValueError(f"Drawing Floor Relation with ID {id} not found")

        return self._drawing_floor_repository.delete(id)
