from io import BytesIO

from azure.storage.blob import BlobServiceClient

from app.core.settings import get_config
from app.domain.interfaces.pdf.pdf_storage import IPDFStorage


class AzurePDFStorageImpl(IPDFStorage):
    """Implementation of PDF storage using Azure Blob Storage"""

    def __init__(
        self, connection_string: str | None = None, container_name: str | None = None
    ):
        """
        Initialize Azure Blob Storage client

        Args:
            connection_string (str | None): Connection string. If None, read from environment variables
            container_name (str | None): Container name. If None, read from environment variables
        """
        settings = get_config().storage
        self.client = BlobServiceClient.from_connection_string(
            connection_string or settings.connection_string
        )
        self.container = self.client.get_container_client(
            container_name or settings.container_name
        )

    def get_pdf_stream(self, blob_name: str) -> BytesIO:
        """
        Get blob as memory stream

        Args:
            blob_name (str): Blob name

        Returns:
            BytesIO: PDF memory stream
        """
        blob_client = self.container.get_blob_client(blob_name)
        download_stream = blob_client.download_blob()
        return BytesIO(download_stream.readall())

    def get_pdf_bytes(self, blob_name: str) -> bytes:
        """
        Get blob as bytes

        Args:
            blob_name (str): Blob name

        Returns:
            bytes: PDF byte data
        """
        blob_client = self.container.get_blob_client(blob_name)
        return blob_client.download_blob().readall()

    def list_blobs(self, prefix: str = "") -> list[str]:
        """
        Get list of blobs

        Args:
            prefix (str): Search prefix

        Returns:
            list[str]: List of blob names
        """
        return [
            blob.name for blob in self.container.list_blobs(name_starts_with=prefix)
        ]

    def upload_pdf(self, blob_name: str, pdf_bytes: bytes) -> None:
        """
        Upload PDF to Azure Blob Storage
        Args:
            blob_name (str): Name of blob to upload
            pdf_bytes (bytes): PDF byte data to upload
        """
        blob_client = self.container.get_blob_client(blob_name)
        blob_client.upload_blob(pdf_bytes, overwrite=True)

    def exists(self, blob_name: str) -> bool:
        """
        Check if specified blob exists
        Args:
            blob_name (str): Name of blob to check
        Returns:
            bool: True if exists, False otherwise
        """
        blob_client = self.container.get_blob_client(blob_name)
        return blob_client.exists()
