"""Floor Room Relation service implementation in the domain layer."""

import logging
from typing import List, Optional, Tuple

from app.domain.interfaces.floor_room_repository_interface import (
    FloorRoomRepositoryInterface,
)
from app.domain.interfaces.floor_room_service_interface import (
    FloorRoomServiceInterface,
)
from app.domain.models.floor_room_models import (
    DomainFloorRoomCreateModel,
    DomainFloorRoomFilterModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)

logger = logging.getLogger(__name__)


class DomainFloorRoomServiceImpl(FloorRoomServiceInterface):
    """Implementation of the Floor Room Relation service in the domain layer."""

    def __init__(
        self,
        floor_room_repository: FloorRoomRepositoryInterface,
    ):
        self._floor_room_repository = floor_room_repository

    def get_floor_room_relation(
        self, id: str
    ) -> DomainFloorRoomResponseModel:
        """
        Retrieve a single floor room relation by its ID.

        Args:
            id: The ID of the floor room relation to retrieve.

        Returns:
            DomainFloorRoomResponseModel: The floor room relation domain model.

        Raises:
            ValueError: If the floor room relation is not found.
        """
        floor_room_relation = self._floor_room_repository.get_by_id(
            floor_room_relation_id=id,
        )
        if floor_room_relation is None:
            raise ValueError("Floor Room Relation not found")

        return floor_room_relation

    def get_floor_room_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorRoomFilterModel] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Get paginated Floor Room Relations.

        Args:
            page: Page number (1-indexed)
            count_per_page: Number of items per page
            filter_params: Optional filtering parameters
            expand: Whether to include related entities
            fetchAll: Whether to fetch all data without pagination

        Returns:
            Tuple of (list of Floor Room Relation domain models, total count, total pages)

        Raises:
            ValueError: If Floor Room Relations not found
        """
        if expand:
            relations, total_count, total_pages = self._floor_room_repository.get_with_relations(
                page=page,
                count_per_page=count_per_page,
                filter_params=filter_params,
                fetchAll=fetchAll,
            )
        else:
            relations, total_count, total_pages = self._floor_room_repository.get_paginated(
                page=page,
                count_per_page=count_per_page,
                filter_params=filter_params,
                fetchAll=fetchAll,
            )

        if relations is None:
            raise ValueError("Floor Room Relations not found")

        return relations, total_count, total_pages

    def create_floor_room_relation(
        self, floor_room_relation_data: DomainFloorRoomCreateModel
    ) -> DomainFloorRoomResponseModel:
        """
        Create a new Floor Room Relation.

        Args:
            floor_room_relation_data: Domain model with Floor Room Relation creation data

        Returns:
            Created Floor Room Relation as domain model

        Raises:
            ValueError: If relation already exists
        """
        # Check if relation already exists
        if self._floor_room_repository.exists_by_floor_and_room(
            floor_room_relation_data.floor_id,
            floor_room_relation_data.room_id
        ):
            raise ValueError(
                f"Relation between floor {floor_room_relation_data.floor_id} "
                f"and room {floor_room_relation_data.room_id} already exists"
            )

        return self._floor_room_repository.create(floor_room_relation_data)

    def update_floor_room_relation(
        self, floor_room_relation_data: DomainFloorRoomUpdateModel
    ) -> DomainFloorRoomResponseModel:
        """
        Update an existing Floor Room Relation.

        Args:
            floor_room_relation_data: Domain model with Floor Room Relation update data

        Returns:
            Updated Floor Room Relation as domain model

        Raises:
            ValueError: If Floor Room Relation not found or relation already exists
        """
        # First check if Floor Room Relation exists
        floor_room_relation = self._floor_room_repository.get_by_id(floor_room_relation_data.id)
        if floor_room_relation is None:
            raise ValueError(f"Floor Room Relation with ID {floor_room_relation_data.id} not found")

        # Check if new relation would create a duplicate (only if both IDs are being updated)
        if floor_room_relation_data.floor_id is not None or floor_room_relation_data.room_id is not None:
            new_floor_id = floor_room_relation_data.floor_id or floor_room_relation.floor_id
            new_room_id = floor_room_relation_data.room_id or floor_room_relation.room_id

            if self._floor_room_repository.exists_by_floor_and_room(
                new_floor_id,
                new_room_id,
                exclude_id=floor_room_relation_data.id
            ):
                raise ValueError(
                    f"Relation between floor {new_floor_id} and room {new_room_id} already exists"
                )

        return self._floor_room_repository.update(floor_room_relation_data)

    def delete_floor_room_relation(self, id: str) -> None:
        """
        Delete a Floor Room Relation by ID.

        Args:
            id: ID of the Floor Room Relation to delete

        Raises:
            ValueError: If Floor Room Relation not found
        """
        # First check if Floor Room Relation exists
        floor_room_relation = self._floor_room_repository.get_by_id(id)
        if floor_room_relation is None:
            raise ValueError(f"Floor Room Relation with ID {id} not found")

        return self._floor_room_repository.delete(id)
