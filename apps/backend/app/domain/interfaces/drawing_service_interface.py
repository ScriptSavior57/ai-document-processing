from typing import Any, Dict, List, Optional

from app.domain.models.drawing_models import (
    DomainDrawingUpdateModel,
    DrawingDomain,
    DrawingModel,
)


class IDrawingService:
    """Interface for the Drawing Service"""

    def get_all_drawings(
        self,
        page: int = 1,
        count_per_page: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[DrawingModel], int]:
        """
        Get all drawings with pagination

        Args:
            page: The page number to return
            count_per_page: The number of items per page
            filters: Optional filters to apply

        Returns:
            A tuple containing the list of drawings and the total count
        """
        pass

    def get_drawing_by_id(self, id: str) -> Optional[DrawingModel]:
        """
        Get a drawing by ID

        Args:
            id: The ID of the drawing

        Returns:
            The drawing if found, None otherwise
        """
        pass

    def get_drawing_by_id_expanded(self, id: str) -> Optional[DrawingModel]:
        """
        Get a drawing by ID with expanded related data

        Args:
            id: The ID of the drawing

        Returns:
            The drawing with related data if found, None otherwise
        """
        pass

    def create_drawing(self, drawing: DrawingDomain) -> DrawingModel:
        """
        Create a new drawing

        Args:
            drawing: The drawing to create

        Returns:
            The created drawing
        """
        pass

    def update_drawing(self, id: str, drawing: DomainDrawingUpdateModel) -> DrawingModel:
        """
        Update a drawing

        Args:
            id: The ID of the drawing to update
            drawing: The updated drawing data

        Returns:
            The updated drawing
        """
        pass

    def soft_delete_drawing(self, id: str) -> None:
        """
        Soft delete a drawing by setting the deleted_at timestamp

        Args:
            id: The ID of the drawing to delete
        """
        pass

    def is_drawing_soft_deleted(self, id: str) -> bool:
        """
        Check if a drawing is soft-deleted

        Args:
            id: The ID of the drawing to check

        Returns:
            True if drawing is soft-deleted, False otherwise
        """
        pass

    def delete_drawing(self, id: str) -> bool:
        """
        Permanently delete a drawing

        Args:
            id: The ID of the drawing to delete

        Returns:
            True if successfully deleted, False otherwise
        """
        pass

    def export_drawings_by_job_id(self, job_id: str) -> List[DrawingModel]:
        """
        Export all drawings for a specific job

        Args:
            job_id: The ID of the job to export drawings for

        Returns:
            List of all drawings for the job
        """
        pass
