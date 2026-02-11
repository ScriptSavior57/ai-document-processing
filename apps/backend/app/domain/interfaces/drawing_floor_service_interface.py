from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_floor_models import (
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorFilterModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)


class DrawingFloorServiceInterface(ABC):
    """Interface for Drawing Floor Relation service"""

    @abstractmethod
    def get_drawing_floor_relation(
        self, id: str
    ) -> DomainDrawingFloorResponseModel:
        """
        Retrieve a drawing floor relation by its ID.

        Args:
            id: The ID of the drawing floor relation to retrieve.

        Returns:
            The drawing floor relation domain model.
        """
        pass

    @abstractmethod
    def get_drawing_floor_relations(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainDrawingFloorFilterModel] = None,
        expand: bool = False
    ) -> Tuple[List[DomainDrawingFloorResponseModel], int, int]:
        """
        Retrieve paginated drawing floor relations with optional filtering.

        Args:
            page: Page number (1-indexed).
            count_per_page: Number of items per page.
            filter_params: Optional filtering parameters.
            expand: Whether to include related entities.

        Returns:
            Tuple of (list of drawing floor relation domain models, total count, total pages).
        """
        pass

    @abstractmethod
    def create_drawing_floor_relation(
        self, domain_create_model: DomainDrawingFloorCreateModel
    ) -> DomainDrawingFloorResponseModel:
        """
        Create a new drawing floor relation.

        Args:
            domain_create_model: Domain model with drawing floor relation creation data.

        Returns:
            The created drawing floor relation as a domain model.
        """
        pass

    @abstractmethod
    def update_drawing_floor_relation(
        self, drawing_floor_relation_data: DomainDrawingFloorUpdateModel
    ) -> DomainDrawingFloorResponseModel:
        """
        Update an existing drawing floor relation.

        Args:
            drawing_floor_relation_data: Domain model with drawing floor relation update data.

        Returns:
            The updated drawing floor relation as a domain model.
        """
        pass

    @abstractmethod
    def delete_drawing_floor_relation(self, id: str) -> None:
        """
        Delete a drawing floor relation.

        Args:
            id: ID of the drawing floor relation to delete.
        """
        pass
