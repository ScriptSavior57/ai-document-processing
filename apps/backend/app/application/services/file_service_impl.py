import logging
from abc import ABC
from io import BytesIO
from typing import Dict, List, Optional, Tuple

from sqlalchemy.orm import Session

from app.application.dtos.file_download_dto import (
    FileDownloadRequestDTO,
    FileDownloadResponseDTO,
)
from app.application.dtos.file_dtos import (
    ApplicationFileExpandResponseDto,
    ApplicationFileResponseDto,
    ApplicationFileSaveDto,
    ApplicationFileUpdateDto,
    FileUploadSaveDTO,
)
from app.application.dtos.file_upload_dto import (
    FileUploadRequestDTO,
    FileUploadResponseDTO,
)
from app.application.dtos.FilePresignedUrlResponseDTO import FilePresignedUrlResponseDTO
from app.application.mappers.file_mapper import FileMapper
from app.domain.services.file_service_impl import DomainFileServiceImpl
from app.domain.services.job_service_impl import DomainJobServiceImpl
from app.infrastructure.repositories.building_job_relation_repository_impl import (
    BuildingJobRelationRepositoryImpl,
)
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)
from app.infrastructure.repositories.file_repository_impl import FileRepositoryImpl
from app.infrastructure.repositories.generation_repository_impl import (
    GenerationRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import (
    JobRepositoryImpl,
)

logger = logging.getLogger(__name__)


class FileServiceInterface(ABC):
    """Interface for file operations."""

    def upload_file(
        self, request: FileUploadRequestDTO, file_data: BytesIO
    ) -> FileUploadResponseDTO:
        pass

    def download_file(
        self, request: FileDownloadRequestDTO
    ) -> tuple[FileDownloadResponseDTO, BytesIO]:
        pass

    def get_file(self, id: str) -> ApplicationFileResponseDto:
        pass

    def get_files(
        self, job_id: str, page: int = 1, countPerPage: int = 10, search: str = None, deleted: bool = False
    ) -> Tuple[List[ApplicationFileResponseDto], int]:
        pass

    def save_file(self, payload: ApplicationFileSaveDto) -> None:
        pass

    def save_files(
        self, payload: List[ApplicationFileSaveDto], job_id: str
    ) -> List[ApplicationFileResponseDto]:
        pass

    def update_file(
        self, id: str, payload: ApplicationFileUpdateDto
    ) -> ApplicationFileResponseDto:
        pass

    def delete_file(self, id: str) -> None:
        pass

    def save_uploaded_file(self, request: FileUploadSaveDTO) -> None:
        pass

    def soft_delete_file(self, file_id: str) -> bool:
        pass

    def generate_presigned_url(
        self, file_name: str, category: str
    ) -> FilePresignedUrlResponseDTO:
        pass


class ApplicationFileServiceImpl(FileServiceInterface):
    """
    Application service implementation for file operations.
    Handles business logic and mapping between domain and application layers.
    """

    def __init__(self, domain_file_service: DomainFileServiceImpl = None, db_session: Session = None):
        """
        Initialize the file service with required domain and job services.
        """
        if domain_file_service:
            self._domain_service = domain_file_service
            # Get session from existing service (if available)
            self._db_session = getattr(domain_file_service, '_db_session', None)
            self._owns_session = False
        elif db_session:
            # Create the service chain with injected session
            file_repository = FileRepositoryImpl(db_session)
            generation_repository = GenerationRepositoryImpl(db_session)
            job_repository = JobRepositoryImpl(db_session)
            building_job_relation_repository = BuildingJobRelationRepositoryImpl(db_session)

            self._domain_service = DomainFileServiceImpl(
                file_repository=file_repository,
                job_repository_impl=job_repository,
                building_job_relation_repository_impl=building_job_relation_repository,
                generation_repository_impl=generation_repository
            )
            self._db_session = db_session
            self._owns_session = False
        else:
            # Require db_session to prevent connection leaks
            raise ValueError("db_session is required")

        # Initialize job service with the same session
        if self._db_session:
            job_repository = JobRepositoryImpl(self._db_session)
            building_repository = BuildingRepositoryImpl(self._db_session)
            self._job_service = DomainJobServiceImpl(
                job_repository,
                building_repository=building_repository,
            )
        else:
            # No fallback – caller must supply db_session
            pass

    def _batch_fetch_jobs(self, job_ids: List[str]) -> Dict[str, any]:
        """
        Batch fetch jobs to avoid N+1 query problem.

        Args:
            job_ids: List of job IDs to fetch

        Returns:
            Dictionary mapping job_id to job data
        """
        if not job_ids:
            return {}

        # Remove duplicates while preserving order
        unique_job_ids = list(dict.fromkeys(job_ids))

        try:
            # Batch fetch jobs
            jobs_map = {}
            for job_id in unique_job_ids:
                try:
                    job_data = self._job_service.get_job(job_id)
                    if job_data:
                        jobs_map[job_id] = job_data
                except Exception:
                    # Skip failed jobs but continue processing
                    pass

            return jobs_map
        except Exception:
            # If batch fetching fails, return empty dict to avoid breaking the entire operation
            return {}

    def get_file(self, id: str) -> ApplicationFileExpandResponseDto:
        """
        Get a file by its ID.

        Args:
            id: The file's unique identifier.

        Returns:
            ApplicationFileExpandResponseDto: The file's details.

        Raises:
            ValueError: If the file is not found.
        """
        file = self._domain_service.get_file(id)
        return FileMapper.to_application_expanded_response_dto(file)

    def get_files(
        self, building_id: str, page: int = 1, countPerPage: int = 10, search: str = None, deleted: bool = False, expand: bool = False
    ) -> Tuple[List[ApplicationFileExpandResponseDto], int]:
        """
        Get a paginated list of files for a building.

        Args:
            building_id: The building's unique identifier.
            page: Page number (1-indexed).
            countPerPage: Number of files per page.
            search: Optional search term to filter files by name.
            deleted: Whether to include deleted files.
            expand: Whether to return expanded file details.

        Returns:
            Tuple[List[ApplicationFileExpandResponseDto], int]: List of files and total count.
        """
        # Calculate limit and offset from page and countPerPage
        limit = countPerPage
        offset = (page - 1) * countPerPage

        files, total_count = self._domain_service.get_files(building_id, limit, offset, search, deleted)

        # Convert domain models to application DTOs
        application_files = [
            FileMapper.to_application_expanded_response_dto(file)
            for file in files
        ]

        return application_files, total_count

    def save_file(
        self, payload: ApplicationFileSaveDto
    ) -> None:
        """
        Save a single file's metadata to the database.
        Args:
            payload: DTO containing file metadata to save.
        Returns:
            None
        """
        domain_file = FileMapper.to_domain_model(payload)
        return self._domain_service.save_file(domain_file)

    def save_files(
        self, payload: List[ApplicationFileSaveDto], building_id: str, job_id: Optional[str] = None
    ) -> List[ApplicationFileResponseDto]:
        """
        Save multiple files' metadata to the database.
        Args:
            payload: List of DTOs containing file metadata to save.
            building_id: The building ID to associate files with.
            job_id: Optional job ID to use for metadata.json generation. If provided, this job_id will be used instead of looking up from building relations.
        Returns:
            List of ApplicationFileResponseDto for each saved file.
        """
        domain_files = [FileMapper.to_domain_model(file) for file in payload]
        saved_files = self._domain_service.save_files(domain_files, building_id, job_id)
        return [FileMapper.to_application_expanded_response_dto(file) for file in saved_files]

    def update_file(
        self, id: str, payload: ApplicationFileUpdateDto
    ) -> ApplicationFileResponseDto:
        """
        Update a file's metadata in the database.
        Args:
            id: The file's unique identifier.
            payload: DTO containing updated file metadata.
        Returns:
            ApplicationFileResponseDto for the updated file.
        """
        domain_file = FileMapper.to_domain_update_model(payload)
        updated_file = self._domain_service.update_file(id, domain_file)
        return FileMapper.to_application_file_response_dto(updated_file)

    def delete_file(self, id: str) -> None:
        """
        Hard delete a file from the database.
        Args:
            id: The file's unique identifier.
        Returns:
            None
        """
        self._domain_service.delete_file(id)

    def soft_delete_file(self, id: str) -> None:
        """
        Soft delete a file by setting its deleted_at timestamp.
        Args:
            id: The file's unique identifier.
        Returns:
            None
        """
        self._domain_service.soft_delete_file(id)
