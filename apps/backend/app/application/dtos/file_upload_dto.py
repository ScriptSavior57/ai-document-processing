# apps/backend/app/application/dtos/file/file_upload_dto.py
from typing import Optional

from pydantic import BaseModel  # type: ignore


class FileUploadRequestDTO(BaseModel):
    """DTO for file upload request."""

    filename: str
    content_type: str
    file_path: Optional[str] = None


class FileUploadResponseDTO(BaseModel):
    """DTO for file upload response."""

    file_id: str
    filename: str
    file_path: str
    content_type: str
