# apps/backend/app/application/dtos/file/file_download_dto.py
from pydantic import BaseModel


class FileDownloadRequestDTO(BaseModel):
    """DTO for file download request."""

    file_id: str


class FileDownloadResponseDTO(BaseModel):
    """DTO for file download response."""

    file_id: str
    filename: str
    content_type: str
