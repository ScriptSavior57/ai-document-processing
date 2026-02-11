from io import BytesIO

from azure.storage.blob import BlobServiceClient

from app.core.settings import get_config
from app.domain.interfaces.file.azulite_file_storage_interface import (
    IAzuliteFileStorage,
)


class AzuliteFileStorage(IAzuliteFileStorage):
    def __init__(self):
        """Initialize the Azure Blob Storage client."""
        settings = get_config().storage
        self.blob_service_client = BlobServiceClient.from_connection_string(
            settings.connection_string
        )
        try:
            self.blob_service_client.create_container(settings.container_name)
        except Exception as e:
            print(e)

    async def upload_file(
        self, file_path: str, file_data: BytesIO, content_type: str
    ) -> None:
        try:
            blob_client = self.blob_service_client.get_blob_client(
                container="images", blob=f"{file_path}.{content_type}"
            )
            blob_client.upload_blob(file_data, blob_type="BlockBlob")
        except Exception as e:
            print(f"An error occurred while uploading the file: {str(e)}")
            # Optional: Add logging or further error handling here
            raise
