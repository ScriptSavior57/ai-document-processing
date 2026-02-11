# apps/backend/app/infrastructure/repositories/file_repository_impl.py
import uuid
from datetime import datetime, timezone
from typing import List, Optional, Tuple
from uuid import uuid4

from sqlalchemy.exc import SQLAlchemyError  # type: ignore
from sqlalchemy.orm import Session  # type: ignore

from app.db.models.associations import BuildingJob
from app.db.models.file import File
from app.domain.models.file_models import (
    DomainFileResponseModel,
    DomainFileSaveModel,
    DomainFileUpdateModel,
    FileItem,
)


class FileRepositoryImpl:

    def __init__(self, db: Session):
        """
        Initialize with database session.

        Args:
            db: SQLAlchemy session (required)
        """
        if not db:
            raise ValueError("Database session is required")
        self._db = db

    def __del__(self):
        """Clean up database session if we own it."""
        # Note: Session cleanup is handled by the caller/dependency injection system
        pass

    def get_file(self, id: str) -> DomainFileResponseModel:
        """
        Retrieve a single file by ID with job_id attached.

        Args:
            id: File identifier

        Returns:
            File object with job_id attribute

        Raises:
            ValueError: If file is not found
        """
        file = self._db.query(File).filter(File.id == id).first()
        if file is None:
            raise ValueError("File not found.")

        return self._attach_job_id_to_file(file)

    def get_files(
        self, building_id: str, limit: int, offset: int, search: str = None, deleted: bool = False
    ) -> Tuple[List[DomainFileResponseModel], int]:
        """
        Retrieve files for a specific building with pagination and filtering.

        Args:
            building_id: Building identifier to filter files by
            limit: Maximum number of files to return
            offset: Number of files to skip for pagination
            search: Optional search term to filter by file name
            deleted: Whether to include soft-deleted files

        Returns:
            Tuple of (list of files with job_id attached, total count)
        """
        # Build base query - get unique files first, then attach job_id separately
        # This prevents duplicates when a building is associated with multiple jobs
        base_query = self._db.query(File)

        # Apply filters to base query
        base_query = self._apply_file_filters_to_files_only(base_query, building_id, search, deleted)

        # Get total count of unique files
        total_count = base_query.count()

        # Apply pagination and get unique files
        files = base_query.offset(offset).limit(limit).all()

        # Attach job_id to each file separately (get the first job for each building)
        files_with_job_ids = []
        for file in files:
            file_with_job_id = self._attach_job_id_to_file(file)
            files_with_job_ids.append(file_with_job_id)

        return files_with_job_ids, total_count

    def _apply_file_filters(self, query, building_id: str, search: Optional[str], deleted: bool):
        """Apply common filters to file queries."""
        query = query.filter(File.building_id == building_id)

        if search:
            query = query.filter(File.file_name.ilike(f"%{search}%"))

        if deleted:
            query = query.filter(File.deleted_at.isnot(None))
        else:
            query = query.filter(File.deleted_at.is_(None))

        return query

    def _apply_file_filters_to_files_only(self, query, building_id: str, search: Optional[str], deleted: bool):
        """Apply common filters to file-only queries (no JOINs)."""
        query = query.filter(File.building_id == building_id)

        if search:
            query = query.filter(File.file_name.ilike(f"%{search}%"))

        if deleted:
            query = query.filter(File.deleted_at.isnot(None))
        else:
            query = query.filter(File.deleted_at.is_(None))

        return query

    def _attach_job_ids_to_files(self, rows: List[Tuple]) -> List[File]:
        """Extract files from query results and attach job_id as dynamic attribute."""
        files = []
        for file, job_id in rows:
            file.job_id = job_id
            files.append(file)
        return files

    def _attach_job_id_to_file(self, file: File) -> File:
        """
        Attach job_id to a single file object by querying the building-job relationship.

        Args:
            file: File object to attach job_id to

        Returns:
            File object with job_id attribute attached
        """
        if file.building_id:
            building_job = self._db.query(BuildingJob).filter(
                BuildingJob.building_id == file.building_id
            ).first()
            file.job_id = building_job.job_id if building_job else None
        else:
            file.job_id = None
        return file

    def save_file(self, payload: DomainFileSaveModel) -> None:
        file = File(
            id=str(uuid4()),
            file_id="",
            file_name=payload.file_name,
            file_path=payload.file_path,
            content_type=payload.content_type,
            type=payload.type,
            building_id=payload.building_id,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc),
            deleted_at=None,
        )
        self._db.add(file)
        self._db.commit()
        self._db.refresh(file)

        return file

    def save_files(self, payload: List[DomainFileSaveModel]) -> List[File]:
        """
        Bulk save multiple files to the database.

        Args:
            payload: List of file save models

        Returns:
            List of saved file objects with job_id attached
        """
        # Create file objects from payload
        files = [
            File(
                id=file.id,
                file_name=file.file_name,
                file_path=file.file_path,
                content_type=file.content_type,
                type=file.type,
                building_id=file.building_id,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
                deleted_at=None,
            )
            for file in payload
        ]

        # Bulk insert and commit
        self._db.add_all(files)
        self._db.commit()

        # Refresh and attach job_id to each file
        for file in files:
            self._db.refresh(file)
            self._attach_job_id_to_file(file)

        return files

    def update_file(self, id: str, payload: DomainFileUpdateModel) -> DomainFileResponseModel:
        """
        Update file metadata with optional field updates.

        Args:
            id: File identifier
            payload: Update payload with optional fields

        Returns:
            Updated file object with job_id attached

        Raises:
            ValueError: If file is not found
        """
        file = self._db.query(File).filter(File.id == id).first()
        if file is None:
            raise ValueError("File not found.")

        # Update only provided fields
        if payload.file_name:
            file.file_name = payload.file_name
        if payload.file_path:
            file.file_path = payload.file_path
        if payload.content_type:
            file.content_type = payload.content_type
        if payload.type:
            file.type = payload.type
        if payload.building_id:
            file.building_id = payload.building_id

        file.updated_at = datetime.now(timezone.utc)
        self._db.commit()
        self._db.refresh(file)

        return self._attach_job_id_to_file(file)

    def delete_file(self, id: str) -> DomainFileResponseModel:
        file = self._db.query(File).filter(File.id == id).first()
        if file is None:
            raise ValueError("File not found.")

        # Store file info before deletion to return
        file_info = file

        # Hard delete - actually remove the record from database
        self._db.delete(file)
        self._db.commit()

        return file_info

    def soft_delete_file(self, id: str) -> DomainFileResponseModel:
        """
        Soft delete a file by setting its deleted_at timestamp.

        Args:
            id: File identifier

        Returns:
            Soft-deleted file object with job_id attached

        Raises:
            ValueError: If file is not found
        """
        file = self._db.query(File).filter(File.id == id).first()
        if file is None:
            raise ValueError("File not found.")

        file.deleted_at = datetime.now(timezone.utc)
        self._db.commit()
        self._db.refresh(file)

        return self._attach_job_id_to_file(file)

    async def save(self, file_item: FileItem) -> FileItem:
        """Save file metadata to database."""
        try:
            # Assign a new ID if not set
            if not file_item.file_id:
                file_item.file_id = str(uuid.uuid4())

            # Create new DB model
            db_file = File(
                file_id=file_item.file_id,
                file_name=file_item.filename,
                file_path=file_item.file_path,
                content_type=file_item.content_type,
                created_at=file_item.created_at,
            )

            # Add to session and commit
            self._db.add(db_file)
            self._db.commit()
            self._db.refresh(db_file)

            # Update domain model with generated ID
            return file_item

        except SQLAlchemyError as e:
            self._db.rollback()
            print(f"Database error: {str(e)}")
            raise

    async def find_by_id(self, file_id: str) -> Optional[FileItem]:
        """Find file by ID."""
        try:
            db_file = self._db.query(File).filter(File.id == file_id).first()

            if not db_file:
                return None

            # Convert to domain model
            return FileItem(
                file_id=db_file.id,
                filename=db_file.file_name,
                file_path=db_file.file_path,
                content_type=db_file.content_type,
                created_at=db_file.created_at,
            )

        except SQLAlchemyError as e:
            print(f"Database error: {str(e)}")
            raise

    async def soft_delete(self, file_id: str) -> bool:
        """Soft delete a file by setting its deleted_at timestamp."""
        try:
            from datetime import datetime, timezone

            # Find the file
            db_file = (
                self._db.query(File)
                .filter(File.id == file_id)
                .first()
            )

            if not db_file:
                return False

            # Set deleted_at timestamp
            db_file.deleted_at = datetime.now(timezone.utc)
            self._db.commit()

            return True

        except SQLAlchemyError as e:
            self._db.rollback()
            print(f"Database error during soft delete: {str(e)}")
            raise
