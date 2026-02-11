from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.floor_room_models import (
    DomainFloorRoomCreateModel,
    DomainFloorRoomFilterModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)


class FloorRoomServiceInterface(ABC):
    """Interface for Floor Room Relation service"""

    @abstractmethod
    def get_floor_room_relation(
        self, id: str
    ) -> DomainFloorRoomResponseModel:
        """
        Retrieve a floor room relation by its ID.

        Args:
            id: The ID of the floor room relation to retrieve.

        Returns:
            The floor room relation domain model.
        """
        pass

    @abstractmethod
    def get_floor_room_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainFloorRoomFilterModel] = None,
        expand: bool = False
    ) -> Tuple[List[DomainFloorRoomResponseModel], int, int]:
        """
        Retrieve paginated floor room relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.
            expand: Whether to include related entities.

        Returns:
            Tuple of (list of floor room relation domain models, total count, total pages).
        """
        pass

    @abstractmethod
    def create_floor_room_relation(
        self, domain_create_model: DomainFloorRoomCreateModel
    ) -> DomainFloorRoomResponseModel:
        """
        Create a new floor room relation.

        Args:
            domain_create_model: Domain model with floor room relation creation data.

        Returns:
            The created floor room relation as a domain model.
        """
        pass

    @abstractmethod
    def update_floor_room_relation(
        self, floor_room_relation_data: DomainFloorRoomUpdateModel
    ) -> DomainFloorRoomResponseModel:
        """
        Update an existing floor room relation.

        Args:
            floor_room_relation_data: Domain model with floor room relation update data.

        Returns:
            The updated floor room relation as a domain model.
        """
        pass

    @abstractmethod
    def delete_floor_room_relation(self, id: str) -> None:
        """
        Delete a floor room relation.

        Args:
            id: ID of the floor room relation to delete.
        """
        pass
