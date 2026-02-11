from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple
from uuid import uuid4

from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.db.models.drawing import Drawing
from app.db.models.file import File
from app.db.models.job import Job
from app.domain.interfaces.drawing.drawing_repository_interface import (
    DrawingRepositoryInterface,
)
from app.domain.interfaces.drawing_repository_interface import IDrawingRepository
from app.domain.models.drawing_models import (
    DomainDrawingCreateModel,
    DomainDrawingResponseModel,
    DomainDrawingUpdateModel,
    DrawingDomain,
    DrawingModel,
    DrawingModelWithContext,
)
from app.domain.models.job_models import DomainJobResponseModel


class DrawingRepositoryImpl(DrawingRepositoryInterface, IDrawingRepository):
    """Implementation of drawing repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session
        """
        self.db = db_session

    def _to_drawing_model(self, domain_model: DomainDrawingResponseModel) -> DrawingModel:
        """Convert DomainDrawingResponseModel to DrawingModel"""
        return DrawingModel(
            id=domain_model.id,
            name=domain_model.name,
            file=domain_model.file,
            uploaded_file_id=domain_model.uploaded_file_id,
            page=domain_model.page,
            extracted_type=domain_model.extracted_type,
            uploaded_drawing_type=domain_model.uploaded_drawing_type,
            job_id=domain_model.job_id,
            created_at=domain_model.created_at,
            updated_at=domain_model.updated_at,
            deleted_at=domain_model.deleted_at,
        )

    def _to_domain_model(
        self,
        drawing: Drawing,
        expand: bool = False
    ) -> DomainDrawingResponseModel:
        """
        Convert DB model to domain model.

        Args:
            drawing: Drawing DB model
            expand: Whether to include expanded related data

        Returns:
            Domain model representation of drawing
        """
        # Basic conversion without expanded data
        # Check if expand is requested
        if not expand:
            return DomainDrawingResponseModel(
                id=drawing.id,
                name=drawing.name,
                file=drawing.file,
                uploaded_file_id=drawing.uploaded_file_id,
                page=drawing.page,
                extracted_type=drawing.extracted_type,
                uploaded_drawing_type=drawing.uploaded_drawing_type,
                job_id=drawing.job_id,
                created_at=drawing.created_at,
                updated_at=drawing.updated_at,
                deleted_at=drawing.deleted_at,
            )

        # Expanded data:
        file_model = None
        job_model = None

        # Try to get file, if any
        if drawing.uploaded_file_id:
            file = (
                self.db.query(File)
                .filter(File.id == drawing.uploaded_file_id, File.deleted_at.is_(None))
                .first()
            )
            if file:
                from app.domain.models.drawing_models import SimpleFileData
                file_model = SimpleFileData(
                    id=file.id,
                    fileName=file.file_name,
                    filePath=getattr(file, "file_path", None),
                    contentType=file.content_type,
                    type=getattr(file, "type", None),
                    createdAt=file.created_at,
                    updatedAt=file.updated_at,
                    name=file.file_name,
                )

        # Try to get job, if any
        if drawing.job_id:
            job = (
                self.db.query(Job)
                .filter(Job.id == drawing.job_id, Job.deleted_at.is_(None))
                .first()
            )
            if job:
                try:
                    job_model = DomainJobResponseModel(
                        id=job.id,
                        name=job.name,
                        status=job.status,
                        year_built=job.year_built,
                        description=job.description,
                        created_at=job.created_at,
                        updated_at=job.updated_at,
                        deleted_at=job.deleted_at,
                    )
                except Exception as e:
                    import logging
                    logger = logging.getLogger(__name__)
                    logger.warning(
                        f"Error creating job model for drawing {drawing.id}: {e}"
                    )

        # If expanded, also set buildings and equipments
        buildings = []
        equipments = []
        # If there is logic for loading associated buildings/equipments, add it here.

        from app.domain.models.drawing_models import DomainDrawingExpandedResponseModel
        return DomainDrawingExpandedResponseModel(
            id=drawing.id,
            name=drawing.name,
            file=drawing.file,
            uploaded_file_id=drawing.uploaded_file_id,
            page=drawing.page,
            extracted_type=drawing.extracted_type,
            uploaded_drawing_type=drawing.uploaded_drawing_type,
            job_id=drawing.job_id,
            created_at=drawing.created_at,
            updated_at=drawing.updated_at,
            buildings=buildings,
            equipments=equipments,
            file_data=file_model,
            job_data=job_model,
        )

    def get_by_id(
        self,
        drawing_id: str,
        expand: bool = False
    ) -> Optional[DomainDrawingResponseModel]:
        """
        Get a drawing by its ID, optionally with expanded data.

        Args:
            drawing_id: ID of the drawing to retrieve
            expand: Whether to include expanded related data

        Returns:
            Drawing domain model or None if not found

        Raises:
            Exception: On database error, logs and returns None
        """
        try:
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == drawing_id, Drawing.deleted_at.is_(None))
                .first()
            )

            if not drawing:
                return None

            return self._to_domain_model(drawing, expand)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching drawing by ID: {e}", exc_info=True)
            return None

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

        Raises:
            Exception: On database error, logs and returns empty result
        """
        try:
            # Base query
            query = self.db.query(Drawing).filter(Drawing.deleted_at.is_(None))

            # Apply job filter if provided
            if job_id:
                query = query.filter(Drawing.job_id == job_id)

            # Get total count for pagination
            total_count = query.count()

            # Apply pagination
            drawings = query.order_by(desc(Drawing.created_at)).offset(offset).limit(limit).all()

            # Convert all drawings using the existing _to_domain_model method
            result = [self._to_domain_model(drawing, expand) for drawing in drawings]
            return result, total_count

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching drawings: {e}", exc_info=True)
            return [], 0

    def create(self, drawing_data: DomainDrawingCreateModel) -> DomainDrawingResponseModel:
        """
        Create a new drawing.

        Args:
            drawing_data: Drawing domain model with creation data

        Returns:
            Created drawing domain model

        Raises:
            ValueError: If drawing with same ID already exists
            Exception: Other database errors (after rollback)
        """
        try:
            # Initialize with required fields
            drawing_dict = {
                "id": str(uuid4()),
                "name": drawing_data.name,
                "uploaded_file_id": drawing_data.uploaded_file_id,
                "job_id": drawing_data.job_id,
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
            }

            # Create a new drawing instance
            new_drawing = Drawing(**drawing_dict)

            self.db.add(new_drawing)
            self.db.commit()
            self.db.refresh(new_drawing)

            return self._to_domain_model(new_drawing)
        except Exception as e:
            self.db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error creating drawing: {e}", exc_info=True)
            raise

    def update(
        self,
        drawing_id: str,
        drawing_data: DomainDrawingUpdateModel
    ) -> DomainDrawingResponseModel:
        """
        Update an existing drawing.

        Args:
            drawing_id: ID of the drawing to update
            drawing_data: Drawing domain model with update data

        Returns:
            Updated drawing domain model

        Raises:
            ValueError: If drawing not found
            Exception: Other database errors (after rollback)
        """
        try:
            # Find existing drawing
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == drawing_id, Drawing.deleted_at.is_(None))
                .first()
            )

            if not drawing:
                raise ValueError(f"Drawing with ID {drawing_id} not found")

            # Update fields
            drawing.name = drawing_data.name

            if drawing_data.uploaded_file_id:
                drawing.uploaded_file_id = drawing_data.uploaded_file_id

            if drawing_data.job_id:
                drawing.job_id = drawing_data.job_id

            drawing.updated_at = datetime.now()

            self.db.commit()
            self.db.refresh(drawing)

            return self._to_domain_model(drawing)
        except Exception as e:
            self.db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating drawing: {e}", exc_info=True)
            raise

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
            Exception: Database errors (after rollback)
        """
        try:
            # First, check if drawing exists (regardless of deleted_at status)
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == drawing_id)
                .first()
            )

            if not drawing:
                return False

            # Check if drawing has been soft deleted first
            if drawing.deleted_at is None:
                raise ValueError(
                    f"Drawing with ID {drawing_id} must be soft deleted before hard deletion. "
                    f"Use soft_delete() first to mark it for deletion."
                )

            # Hard delete - permanently remove from database
            # (only if it was already soft deleted)
            self.db.delete(drawing)
            self.db.commit()

            return True
        except ValueError:
            # Re-raise ValueError to be handled by domain layer
            raise
        except Exception as e:
            self.db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error hard deleting drawing: {e}", exc_info=True)
            raise

    def soft_delete(self, drawing_id: str) -> bool:
        """
        Soft delete a drawing by setting its deleted_at timestamp.

        Args:
            drawing_id: ID of the drawing to soft delete

        Returns:
            True if soft deletion was successful, False if drawing not found

        Raises:
            Exception: Database errors (after rollback)
        """
        try:
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == drawing_id, Drawing.deleted_at.is_(None))
                .first()
            )

            if not drawing:
                return False

            # Soft delete - set deleted_at timestamp
            drawing.deleted_at = datetime.now()
            self.db.commit()

            return True
        except Exception as e:
            self.db.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error soft deleting drawing: {e}", exc_info=True)
            raise

    # IDrawingRepository interface methods

    def get_all_drawings(
        self,
        page: int = 1,
        count_per_page: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> tuple[List[DrawingModel], int]:
        """
        Get all drawings with pagination (IDrawingRepository interface).

        Args:
            page: The page number to return
            count_per_page: The number of items per page
            filters: Optional filters to apply (job_id, search, type, deleted)

        Returns:
            A tuple containing the list of drawings and the total count
        """
        try:
            filters = filters or {}
            job_id = filters.get("job_id")
            search = filters.get("search")
            drawing_type = filters.get("type")
            include_deleted = filters.get("deleted", False)

            # Base query
            query = self.db.query(Drawing)

            # Filter by deleted status
            if not include_deleted:
                query = query.filter(Drawing.deleted_at.is_(None))
            else:
                # Include all drawings (both deleted and non-deleted)
                pass

            # Apply job filter if provided
            if job_id:
                query = query.filter(Drawing.job_id == job_id)

            # Apply search filter if provided
            if search:
                query = query.filter(Drawing.name.ilike(f"%{search}%"))

            # Apply type filter if provided
            if drawing_type:
                query = query.filter(Drawing.uploaded_drawing_type == drawing_type)

            # Get total count for pagination
            total_count = query.count()

            # Calculate offset
            offset = (page - 1) * count_per_page

            # Apply pagination
            drawings = query.order_by(desc(Drawing.created_at)).offset(offset).limit(count_per_page).all()

            # Convert to DrawingModel
            result = [self._to_drawing_model(self._to_domain_model(drawing, expand=False)) for drawing in drawings]
            return result, total_count

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching drawings: {e}", exc_info=True)
            return [], 0

    def get_by_drawing_id(self, id: str) -> Optional[DrawingModel]:
        """
        Get a drawing by ID (IDrawingRepository interface).

        Args:
            id: The ID of the drawing

        Returns:
            The drawing if found, None otherwise
        """
        domain_model = self.get_by_id(id, expand=False)
        if not domain_model:
            return None
        return self._to_drawing_model(domain_model)

    def get_drawing_by_id_expanded(self, id: str) -> Optional[DrawingModelWithContext]:
        """
        Get a drawing by ID with expanded related data (IDrawingRepository interface).

        Args:
            id: The ID of the drawing

        Returns:
            The drawing with related data if found, None otherwise
        """
        try:
            # Get the drawing
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == id, Drawing.deleted_at.is_(None))
                .first()
            )

            if not drawing:
                return None

            # Get previous and next drawings (same job, ordered by created_at)
            job_id = drawing.job_id
            if job_id:
                # Get previous drawing (created before this one)
                previous_drawing = (
                    self.db.query(Drawing)
                    .filter(
                        Drawing.job_id == job_id,
                        Drawing.deleted_at.is_(None),
                        Drawing.created_at < drawing.created_at
                    )
                    .order_by(desc(Drawing.created_at))
                    .first()
                )

                # Get next drawing (created after this one)
                next_drawing = (
                    self.db.query(Drawing)
                    .filter(
                        Drawing.job_id == job_id,
                        Drawing.deleted_at.is_(None),
                        Drawing.created_at > drawing.created_at
                    )
                    .order_by(Drawing.created_at)
                    .first()
                )

                # Convert to models
                main_model = self._to_drawing_model(self._to_domain_model(drawing, expand=False))
                previous_model = self._to_drawing_model(self._to_domain_model(previous_drawing, expand=False)) if previous_drawing else None
                next_model = self._to_drawing_model(self._to_domain_model(next_drawing, expand=False)) if next_drawing else None

                return DrawingModelWithContext(
                    id=main_model.id,
                    name=main_model.name,
                    file=main_model.file,
                    uploaded_file_id=main_model.uploaded_file_id,
                    page=main_model.page,
                    extracted_type=main_model.extracted_type,
                    uploaded_drawing_type=main_model.uploaded_drawing_type,
                    job_id=main_model.job_id,
                    created_at=main_model.created_at,
                    updated_at=main_model.updated_at,
                    deleted_at=main_model.deleted_at,
                    previous_drawing=previous_model,
                    next_drawing=next_model
                )
            else:
                # No job_id, return without context
                main_model = self._to_drawing_model(self._to_domain_model(drawing, expand=False))
                return DrawingModelWithContext(
                    id=main_model.id,
                    name=main_model.name,
                    file=main_model.file,
                    uploaded_file_id=main_model.uploaded_file_id,
                    page=main_model.page,
                    extracted_type=main_model.extracted_type,
                    uploaded_drawing_type=main_model.uploaded_drawing_type,
                    job_id=main_model.job_id,
                    created_at=main_model.created_at,
                    updated_at=main_model.updated_at,
                    deleted_at=main_model.deleted_at,
                    previous_drawing=None,
                    next_drawing=None
                )

        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching drawing by ID expanded: {e}", exc_info=True)
            return None

    def create_drawing(self, drawing: DrawingDomain) -> DrawingModel:
        """
        Create a new drawing (IDrawingRepository interface).

        Args:
            drawing: The drawing to create

        Returns:
            The created drawing
        """
        # Convert DrawingDomain to DomainDrawingCreateModel
        create_model = DomainDrawingCreateModel(
            name=drawing.name,
            file=drawing.file,
            uploaded_file_id=drawing.uploaded_file_id,
            page=drawing.page,
            extracted_type=drawing.extracted_type,
            uploaded_drawing_type=drawing.uploaded_drawing_type,
            job_id=drawing.job_id,
        )

        domain_model = self.create(create_model)
        return self._to_drawing_model(domain_model)

    def update_drawing(self, id: str, drawing: DomainDrawingUpdateModel) -> DrawingModel:
        """
        Update a drawing (IDrawingRepository interface).

        Args:
            id: The ID of the drawing to update
            drawing: The updated drawing data

        Returns:
            The updated drawing
        """
        domain_model = self.update(id, drawing)
        return self._to_drawing_model(domain_model)

    def soft_delete_drawing(self, id: str) -> None:
        """
        Soft delete a drawing by setting the deleted_at timestamp (IDrawingRepository interface).

        Args:
            id: The ID of the drawing to delete
        """
        self.soft_delete(id)

    def is_drawing_soft_deleted(self, id: str) -> bool:
        """
        Check if a drawing is soft-deleted (IDrawingRepository interface).

        Args:
            id: The ID of the drawing to check

        Returns:
            True if drawing is soft-deleted, False otherwise
        """
        try:
            drawing = (
                self.db.query(Drawing)
                .filter(Drawing.id == id)
                .first()
            )
            if not drawing:
                return False
            return drawing.deleted_at is not None
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error checking if drawing is soft-deleted: {e}", exc_info=True)
            return False

    def delete_drawing(self, id: str) -> None:
        """
        Permanently delete a drawing (IDrawingRepository interface).

        Args:
            id: The ID of the drawing to delete
        """
        self.delete(id)
