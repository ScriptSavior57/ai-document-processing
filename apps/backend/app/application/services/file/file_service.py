"""File service interface and implementation."""

from abc import ABC, abstractmethod
from io import BytesIO

from app.application.dtos.file_download_dto import (
    FileDownloadRequestDTO,
    FileDownloadResponseDTO,
)
from app.application.dtos.file_dtos import FileUploadSaveDTO
from app.application.dtos.file_upload_dto import (
    FileUploadRequestDTO,
    FileUploadResponseDTO,
)
from app.application.dtos.FilePresignedUrlResponseDTO import FilePresignedUrlResponseDTO
from app.application.mappers.file_mapper import FileMapper
from app.application.services.file_service_impl import FileServiceInterface
from app.domain.interfaces.file.file_repository_interface import IFileRepository
from app.domain.interfaces.file.file_storage_interface import IFileStorage


class FileApplicationService(ABC):
    """Interface for file operations."""

    @abstractmethod
    async def upload_file(
        self, request: FileUploadRequestDTO, file_data: BytesIO
    ) -> FileUploadResponseDTO:
        """Upload a file.

        Args:
            request: Upload request DTO
            file_data: File content

        Returns:
            FileUploadResponseDTO: Upload response DTO
        """
        pass

    @abstractmethod
    async def download_file(
        self, request: FileDownloadRequestDTO
    ) -> tuple[FileDownloadResponseDTO, BytesIO]:
        """Download a file.

        Args:
            request: Download request DTO

        Returns:
            tuple[FileDownloadResponseDTO, BytesIO]: Download response DTO and file content
        """
        pass

    @abstractmethod
    async def save_uploaded_file(self, request: FileUploadSaveDTO) -> None:
        """Save uploaded file metadata after S3 upload."""
        pass

    @abstractmethod
    async def soft_delete_file(self, file_id: str) -> bool:
        """Soft delete a file by setting its deleted_at timestamp.

        Args:
            file_id: ID of the file to soft delete

        Returns:
            bool: True if the file was soft deleted, False if the file was not found
        """
        pass

    @abstractmethod
    async def generate_presigned_url(
        self, file_name: str, category: str
    ) -> FilePresignedUrlResponseDTO:
        """Generate presigned URL for file upload."""
        pass


class FileApplicationServiceImpl(FileServiceInterface):

    """Implementation of file service."""

    def __init__(self, file_repository: IFileRepository, file_storage: IFileStorage):
        """Initialize file service.

        Args:
            file_repository: Repository for file persistence
            file_storage: Storage for file content
        """
        self._file_repository = file_repository
        self._file_storage = file_storage

    async def upload_file(
        self, request: FileUploadRequestDTO, file_data: BytesIO
    ) -> FileUploadResponseDTO:
        allowed_extensions = [".pdf", ".dwg"]
        if not any(request.file_name.endswith(ext) for ext in allowed_extensions):
            raise ValueError("Unsupported file type")

        # Check for duplicate
        existing_file = await self._file_repository.find_by_name(request.file_name)
        if existing_file:
            raise ValueError("File with the same name already exists")

        file_item = FileMapper.to_domain(request)

        await self._file_storage.upload_file(
            file_path=file_item.file_path,
            file_data=file_data,
            content_type=file_item.content_type,
        )

        saved_file = await self._file_repository.save(file_item)

        return FileMapper.to_upload_response_dto(saved_file)

    async def download_file(
        self, request: FileDownloadRequestDTO
    ) -> tuple[FileDownloadResponseDTO, BytesIO]:
        """Download a file.

        Args:
            request: Download request DTO

        Returns:
            tuple[FileDownloadResponseDTO, BytesIO]: Download response DTO and file content
        """
        # Find file metadata
        file_item = await self._file_repository.find_by_id(request.file_id)
        if not file_item:
            raise ValueError(f"File not found: {request.file_id}")

        # Get file content from storage
        file_data = await self._file_storage.download_file(file_item.file_path)

        # Return response DTO and file content
        return FileMapper.to_download_response_dto(file_item), file_data

    async def save_uploaded_file(self, request: FileUploadSaveDTO) -> None:
        """Save uploaded file metadata after S3 upload."""
        file_item = FileMapper.from_upload_save_dto(request)
        await self._file_repository.save(file_item)

    async def soft_delete_file(self, file_id: str) -> bool:
        """Soft delete a file by setting its deleted_at timestamp.

        Args:
            file_id: ID of the file to soft delete

        Returns:
            bool: True if the file was soft deleted, False if the file was not found

        Raises:
            ValueError: If the file could not be soft deleted
        """
        try:
            success = await self._file_repository.soft_delete(file_id)
            if not success:
                raise ValueError(f"File with ID {file_id} not found")
            return success
        except Exception as e:
            raise ValueError(f"Error soft deleting file: {str(e)}")

    async def generate_presigned_url(
        self, file_name: str, category: str
    ) -> FilePresignedUrlResponseDTO:
        """Generate presigned URL for file upload."""

        # Call to Infra Layer (IFileStorage) to get the presigned URL
        presigned_url = await self._file_storage.get_presigned_url_for_file(
            file_name, category
        )

        if not presigned_url:
            raise ValueError("Error generating presigned URL")

        return FilePresignedUrlResponseDTO(
            presigned_url=presigned_url, file_name=file_name, category=category
        )
