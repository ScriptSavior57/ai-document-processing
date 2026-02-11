"""File repository interface."""
from abc import ABC, abstractmethod
from typing import IO, Optional

from app.domain.models.file_models import (
    FileItem,
    FileResponseDTO,
    FileUploadRequestDTO,
)


class IFileRepository(ABC):
    """Interface for file repository."""

    @abstractmethod
    async def save(self, file_item: FileItem) -> FileItem:
        """Save file metadata.

        Args:
            file_item: File domain model

        Returns:
            FileItem: Updated file domain model
        """
        pass

    @abstractmethod
    async def find_by_id(self, file_id: str) -> Optional[FileItem]:
        """Find file by ID.

        Args:
            file_id: File ID to find

        Returns:
            Optional[FileItem]: File domain model if found, None otherwise
        """
        pass

    @abstractmethod
    async def soft_delete(self, file_id: str) -> bool:
        """Soft delete a file by setting its deleted_at timestamp.

        Args:
            file_id: File ID to soft delete

        Returns:
            bool: True if file was soft deleted, False if file was not found
        """
        pass
    @abstractmethod
    async def upload_file(self, request_dto: FileUploadRequestDTO, file_stream: IO) -> FileResponseDTO:
        pass

    @abstractmethod
    async def download_file(self, file_id: str) -> IO:
        pass
