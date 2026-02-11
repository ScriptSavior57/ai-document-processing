"""Drawing Room Relation service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.drawing_room_repository_interface import (
    DrawingRoomRepositoryInterface,
)
from app.domain.interfaces.drawing_room_service_interface import (
    DrawingRoomServiceInterface,
)
from app.domain.models.drawing_room_models import (
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomFilterModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainDrawingRoomServiceImpl(DrawingRoomServiceInterface):
    """Implementation of the Drawing Room Relation service in the domain layer."""

    def __init__(
        self,
        drawing_room_repository: DrawingRoomRepositoryInterface,
    ):
        self._drawing_room_repository = drawing_room_repository

    def get_drawing_room_relation(
        self, id: str
    ) -> DomainDrawingRoomResponseModel:
        """
        Retrieve a single drawing room relation by its ID.

        Args:
            id: The ID of the drawing room relation to retrieve.

        Returns:
            DomainDrawingRoomResponseModel: The drawing room relation domain model.

        Raises:
            ValueError: If the drawing room relation is not found.
        """
        drawing_room_relation = self._drawing_room_repository.get_by_id(
            drawing_room_relation_id=id,
        )
        if drawing_room_relation is None:
            raise ValueError("Drawing Room Relation not found")

        return drawing_room_relation

    def get_drawing_room_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Get paginated Drawing Room Relations.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters
            expand: Whether to include related entities
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (list of Drawing Room Relation domain models, total count, total pages)

        Raises:
            ValueError: If Drawing Room Relations not found
        """
        if expand:
            relations, total_count, total_pages = self._drawing_room_repository.get_with_relations(
                page=page,
                count_per_page=count_per_page,
                filter_params=filter_params,
                fetchAll=fetchAll,
            )
        else:
            relations, total_count, total_pages = self._drawing_room_repository.get_paginated(
                page=page,
                count_per_page=count_per_page,
                filter_params=filter_params,
                fetchAll=fetchAll,
            )

        if relations is None:
            raise ValueError("Drawing Room Relations not found")

        return relations, total_count, total_pages

    def create_drawing_room_relation(
        self, drawing_room_relation_data: DomainDrawingRoomCreateModel
    ) -> DomainDrawingRoomResponseModel:
        """
        Create a new Drawing Room Relation.

        Args:
            drawing_room_relation_data: Domain model with Drawing Room Relation creation data

        Returns:
            Created Drawing Room Relation as domain model

        Raises:
            ValueError: If relation already exists
        """
        # Check if relation already exists
        if self._drawing_room_repository.exists_by_drawing_and_room(
            drawing_room_relation_data.drawing_id,
            drawing_room_relation_data.room_id
        ):
            raise ValueError(
                f"Relation between drawing {drawing_room_relation_data.drawing_id} "
                f"and room {drawing_room_relation_data.room_id} already exists"
            )

        return self._drawing_room_repository.create(drawing_room_relation_data)

    def update_drawing_room_relation(
        self, drawing_room_relation_data: DomainDrawingRoomUpdateModel
    ) -> DomainDrawingRoomResponseModel:
        """
        Update an existing Drawing Room Relation.

        Args:
            drawing_room_relation_data: Domain model with Drawing Room Relation update data

        Returns:
            Updated Drawing Room Relation as domain model

        Raises:
            ValueError: If Drawing Room Relation not found or relation already exists
        """
        # First check if Drawing Room Relation exists
        drawing_room_relation = self._drawing_room_repository.get_by_id(drawing_room_relation_data.id)
        if drawing_room_relation is None:
            raise ValueError(f"Drawing Room Relation with ID {drawing_room_relation_data.id} not found")

        # Check if new relation would create a duplicate (only if both IDs are being updated)
        if drawing_room_relation_data.drawing_id is not None or drawing_room_relation_data.room_id is not None:
            new_drawing_id = drawing_room_relation_data.drawing_id or drawing_room_relation.drawing_id
            new_room_id = drawing_room_relation_data.room_id or drawing_room_relation.room_id

            if self._drawing_room_repository.exists_by_drawing_and_room(
                new_drawing_id,
                new_room_id,
                exclude_id=drawing_room_relation_data.id
            ):
                raise ValueError(
                    f"Relation between drawing {new_drawing_id} and room {new_room_id} already exists"
                )

        return self._drawing_room_repository.update(drawing_room_relation_data)

    def delete_drawing_room_relation(self, id: str) -> None:
        """
        Delete a Drawing Room Relation by ID.

        Args:
            id: ID of the Drawing Room Relation to delete

        Raises:
            ValueError: If Drawing Room Relation not found
        """
        # First check if Drawing Room Relation exists
        drawing_room_relation = self._drawing_room_repository.get_by_id(id)
        if drawing_room_relation is None:
            raise ValueError(f"Drawing Room Relation with ID {id} not found")

        return self._drawing_room_repository.delete(id)
