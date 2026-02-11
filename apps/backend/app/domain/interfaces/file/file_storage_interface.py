"""File storage interface."""
from abc import ABC, abstractmethod
from io import BytesIO


class IFileStorage(ABC):
    """Interface for file storage."""

    @abstractmethod
    async def upload_file(
        self, file_path: str, file_data: BytesIO, content_type: str
    ) -> str:
        """Upload file to storage.

        Args:
            file_path: Path to save the file
            file_data: File content
            content_type: Content type of the file

        Returns:
            str: URL of the uploaded file
        """
        pass

    @abstractmethod
    async def download_file(self, file_path: str) -> BytesIO:
        """Download file from storage.

        Args:
            file_path: Path of the file to download

        Returns:
            BytesIO: File content
        """
        pass

    @abstractmethod
    async def get_presigned_url_for_file(self, file_name: str, category: str) -> str:
        """Generate presigned URL for file upload.

        Args:
            file_name: Name of the file
            category: Category of the file

        Returns:
            str: Presigned URL
        """
        pass


