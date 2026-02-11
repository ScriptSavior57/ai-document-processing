from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.domain.models.drawing_models import (
    DomainDrawingCreateModel,
    DomainDrawingResponseModel,
    DomainDrawingUpdateModel,
)


class DrawingRepositoryInterface(ABC):
    """Interface for drawing repository implementations."""

    @abstractmethod
    def get_by_id(self, drawing_id: str, expand: bool = False) -> Optional[DomainDrawingResponseModel]:
        """
        Get a drawing by its ID, optionally with expanded data.

        Args:
            drawing_id: ID of the drawing to retrieve
            expand: Whether to include expanded related data

        Returns:
            Drawing domain model or None if not found
        """
        pass

    @abstractmethod
    def get_all(
        self,
        job_id: Optional[str] = None,
        limit: int = 10,
        offset: int = 0,
        expand: bool = False
    ) -> Tuple[List[DomainDrawingResponseModel], int]:
        """
        Get all drawings with optional filtering and pagination.

        Args:
            job_id: Optional job ID to filter drawings
            limit: Maximum number of drawings to return
            offset: Number of drawings to skip
            expand: Whether to include expanded related data

        Returns:
            Tuple of (drawings list, total count)
        """
        pass

    @abstractmethod
    def create(self, drawing_data: DomainDrawingCreateModel) -> DomainDrawingResponseModel:
        """
        Create a new drawing.

        Args:
            drawing_data: Drawing domain model with creation data

        Returns:
            Created drawing domain model
        """
        pass

    @abstractmethod
    def update(self, drawing_id: str, drawing_data: DomainDrawingUpdateModel) -> DomainDrawingResponseModel:
        """
        Update an existing drawing.

        Args:
            drawing_id: ID of the drawing to update
            drawing_data: Drawing domain model with update data

        Returns:
            Updated drawing domain model
        """
        pass

    @abstractmethod
    def delete(self, drawing_id: str) -> bool:
        """
        Hard delete a drawing by its ID (permanently removes the record).

        NOTE: Hard delete can only be performed on drawings that have already been soft deleted.
        This provides a two-step safety mechanism for permanent deletion.

        Args:
            drawing_id: ID of the drawing to delete

        Returns:
            True if deletion was successful, False if drawing not found

        Raises:
            ValueError: If drawing exists but has not been soft deleted first
        """
        pass

    @abstractmethod
    def soft_delete(self, drawing_id: str) -> bool:
        """
        Soft delete a drawing by setting its deleted_at timestamp.

        Args:
            drawing_id: ID of the drawing to soft delete

        Returns:
            True if soft deletion was successful, False if drawing not found
        """
        pass
