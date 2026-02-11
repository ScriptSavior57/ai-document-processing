from typing import Any, Dict, List, Optional

from app.domain.interfaces.drawing_repository_interface import IDrawingRepository
from app.domain.interfaces.drawing_service_interface import IDrawingService
from app.domain.models.drawing_models import (
    DomainDrawingUpdateModel,
    DrawingDomain,
    DrawingModel,
)


class DrawingService(IDrawingService):
    """Implementation of the Drawing Service using snake_case"""

    def __init__(self, drawing_repository: IDrawingRepository):
        self._drawing_repository = drawing_repository

    def get_all_drawings(
        self,
        page: int = 1,
        count_per_page: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[DrawingModel], int]:
        """Get all drawings with pagination"""
        return self._drawing_repository.get_all_drawings(page, count_per_page, filters)

    def get_drawing_by_id(self, id: str) -> Optional[DrawingModel]:
        """Get a drawing by ID"""
        return self._drawing_repository.get_by_drawing_id(id)

    def get_drawing_by_id_expanded(self, id: str) -> Optional[DrawingModel]:
        """Get a drawing by ID with expanded related data"""
        return self._drawing_repository.get_drawing_by_id_expanded(id)

    def create_drawing(self, drawing: DrawingDomain) -> DrawingModel:
        """Create a new drawing"""
        return self._drawing_repository.create_drawing(drawing)

    def update_drawing(self, id: str, drawing: DomainDrawingUpdateModel) -> DrawingModel:
        """Update an existing drawing"""
        return self._drawing_repository.update_drawing(id, drawing)

    def soft_delete_drawing(self, id: str) -> None:
        """Soft delete a drawing by setting the deleted_at timestamp"""
        self._drawing_repository.soft_delete_drawing(id)

    def is_drawing_soft_deleted(self, id: str) -> bool:
        """Check if a drawing is soft-deleted"""
        try:
            return self._drawing_repository.is_drawing_soft_deleted(id)
        except Exception:
            return False

    def delete_drawing(self, id: str) -> bool:
        """Permanently delete a drawing"""
        try:
            self._drawing_repository.delete_drawing(id)
            return True
        except Exception:
            return False

    def export_drawings_by_job_id(self, job_id: str) -> List[DrawingModel]:
        """Export all drawings for a specific job"""
        # Use the existing get_all_drawings method with job_id filter
        # Set a high count_per_page to get all drawings for the job
        filters = {"job_id": job_id}
        drawings, _ = self._drawing_repository.get_all_drawings(
            page=1,
            count_per_page=10000,  # Large number to get all drawings
            filters=filters
        )
        return drawings
