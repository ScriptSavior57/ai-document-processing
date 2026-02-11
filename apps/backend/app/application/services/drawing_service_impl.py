from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy.orm import Session  # type: ignore

from app.application.dtos.drawing_dtos import (
    ApplicationDrawingCreateRequestDto,
    ApplicationDrawingExportResponseDto,
    ApplicationDrawingResponseDto,
    ApplicationDrawingUpdateRequestDto,
    ApplicationDrawingWithContextResponseDto,
)
from app.application.mappers.drawing_mapper import DrawingMapper
from app.domain.services.drawing_service import DrawingService
from app.infrastructure.repositories.drawing_repository_impl import (
    DrawingRepositoryImpl,
)


class DrawingServiceInterface:
    def get_drawing(
        self, drawing_id: str, expand: bool = False
    ) -> ApplicationDrawingResponseDto:
        """Get a drawing by ID, optionally with expanded data."""
        pass

    def create_drawing(
        self, drawing_dto: ApplicationDrawingCreateRequestDto
    ) -> ApplicationDrawingResponseDto:
        """Create a new drawing."""
        pass

    def update_drawing(
        self, drawing_id: str, drawing_dto: ApplicationDrawingUpdateRequestDto
    ) -> ApplicationDrawingResponseDto:
        """Update an existing drawing."""
        pass

    def delete_drawing(self, drawing_id: str) -> None:
        """
        Hard delete a drawing (permanently removes the record).

        NOTE: Hard delete can only be performed on drawings that have already been soft deleted.
        This provides a two-step safety mechanism for permanent deletion.
        """
        pass

    def soft_delete_drawing(self, drawing_id: str) -> None:
        """Soft delete a drawing by setting its deleted_at timestamp."""
        pass


class DrawingApplicationService:
    """Application service for drawings - handles camelCase interface"""

    def __init__(self, db: Session):
        """
        Initialize the drawing application service with database session
        """
        # Create repository
        drawing_repository = DrawingRepositoryImpl(db)

        # Create domain service
        self._drawing_service = DrawingService(drawing_repository)

    def getAllDrawings(
        self,
        page: int = 1,
        countPerPage: int = 1000,
        filters: Optional[Dict[str, Any]] = None
    ) -> Tuple[List[ApplicationDrawingResponseDto], int]:
        """Get all drawings with pagination"""
        # Convert camelCase filters to snake_case for domain layer
        domain_filters = None
        if filters:
            domain_filters = {}
            for key, value in filters.items():
                if key == "jobId":
                    domain_filters["job_id"] = value
                elif key == "expand":
                    # Ignore expand parameter but don't pass it to domain layer
                    continue
                else:
                    domain_filters[key] = value

        # Get drawings from domain service
        drawings, total = self._drawing_service.get_all_drawings(page, countPerPage, domain_filters)

        # Convert to application DTOs
        response_dtos = []
        for drawing in drawings:
            dto = DrawingMapper.to_response_dto(drawing)
            response_dtos.append(dto)

        return response_dtos, total

    def getDrawingById(self, id: str) -> Optional[ApplicationDrawingResponseDto]:
        """Get a drawing by ID"""
        drawing = self._drawing_service.get_drawing_by_id(id)
        if not drawing:
            return None
        return DrawingMapper.to_response_dto(drawing)

    def getDrawingByIdExpanded(self, id: str) -> Optional[ApplicationDrawingWithContextResponseDto]:
        """Get a drawing by ID with context (previous/next drawings)"""
        drawing = self._drawing_service.get_drawing_by_id_expanded(id)
        if not drawing:
            return None

        return DrawingMapper.to_response_dto_with_context(drawing)

    def createDrawing(self, drawingData: ApplicationDrawingCreateRequestDto) -> ApplicationDrawingResponseDto:
        """Create a new drawing"""
        drawing_domain = DrawingMapper.to_domain_create(drawingData)
        created_drawing = self._drawing_service.create_drawing(drawing_domain)
        return DrawingMapper.to_response_dto(created_drawing)

    def updateDrawing(self, id: str, drawingData: ApplicationDrawingUpdateRequestDto) -> Optional[ApplicationDrawingResponseDto]:
        """Update an existing drawing"""
        # Check if drawing exists
        existing_drawing = self._drawing_service.get_drawing_by_id(id)
        if not existing_drawing:
            return None

        drawing_domain = DrawingMapper.to_domain_update(drawingData)
        updated_drawing = self._drawing_service.update_drawing(id, drawing_domain)
        return DrawingMapper.to_response_dto(updated_drawing)

    def softDeleteDrawing(self, id: str) -> bool:
        """Soft delete a drawing by setting the deleted_at timestamp"""
        try:
            # Check if drawing exists
            existing_drawing = self._drawing_service.get_drawing_by_id(id)
            if not existing_drawing:
                return False

            self._drawing_service.soft_delete_drawing(id)
            return True
        except Exception:
            raise

    def isDrawingSoftDeleted(self, id: str) -> bool:
        """Check if a drawing is soft-deleted"""
        try:
            return self._drawing_service.is_drawing_soft_deleted(id)
        except Exception:
            return False

    def deleteDrawing(self, id: str) -> bool:
        """Permanently delete a drawing"""
        try:
            # The domain service will handle checking if drawing exists
            result = self._drawing_service.delete_drawing(id)
            return result
        except Exception:
            return False

    def exportDrawingsByJobId(self, job_id: str) -> ApplicationDrawingExportResponseDto:
        """Export all drawings for a specific job"""
        # Get drawings from domain service
        drawings = self._drawing_service.export_drawings_by_job_id(job_id)

        # Convert to application DTOs
        drawing_dtos = []
        for drawing in drawings:
            dto = DrawingMapper.to_response_dto(drawing)
            drawing_dtos.append(dto)

        # Create export response
        return ApplicationDrawingExportResponseDto(
            job_id=job_id,
            total_count=len(drawing_dtos),
            drawings=drawing_dtos,
            exported_at=datetime.now()
        )
