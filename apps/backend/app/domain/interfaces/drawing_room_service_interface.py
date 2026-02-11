from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_room_models import (
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomFilterModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)


class DrawingRoomServiceInterface(ABC):
    """Interface for Drawing Room Relation service"""

    @abstractmethod
    def get_drawing_room_relation(
        self, id: str
    ) -> DomainDrawingRoomResponseModel:
        """
        Retrieve a drawing room relation by its ID.

        Args:
            id: The ID of the drawing room relation to retrieve.

        Returns:
            The drawing room relation domain model.
        """
        pass

    @abstractmethod
    def get_drawing_room_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingRoomFilterModel] = None,
        expand: bool = False
    ) -> Tuple[List[DomainDrawingRoomResponseModel], int, int]:
        """
        Retrieve paginated drawing room relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.
            expand: Whether to include related entities.

        Returns:
            Tuple of (list of drawing room relation domain models, total count, total pages).
        """
        pass

    @abstractmethod
    def create_drawing_room_relation(
        self, domain_create_model: DomainDrawingRoomCreateModel
    ) -> DomainDrawingRoomResponseModel:
        """
        Create a new drawing room relation.

        Args:
            domain_create_model: Domain model with drawing room relation creation data.

        Returns:
            The created drawing room relation as a domain model.
        """
        pass

    @abstractmethod
    def update_drawing_room_relation(
        self, drawing_room_relation_data: DomainDrawingRoomUpdateModel
    ) -> DomainDrawingRoomResponseModel:
        """
        Update an existing drawing room relation.

        Args:
            drawing_room_relation_data: Domain model with drawing room relation update data.

        Returns:
            The updated drawing room relation as a domain model.
        """
        pass

    @abstractmethod
    def delete_drawing_room_relation(self, id: str) -> None:
        """
        Delete a drawing room relation.

        Args:
            id: ID of the drawing room relation to delete.
        """
        pass
