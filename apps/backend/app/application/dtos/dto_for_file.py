from typing import List, Optional

from pydantic import BaseModel


class CreateFileDTO(BaseModel):
    name: str
    folder_id: int  # Folder where the file is stored
    content_type: Optional[str] = "application/octet-stream"  # Default content type
    description: Optional[str] = None  # Optional description


class UpdateFileDTO(BaseModel):
    id: int  # The ID of the file to update
    name: Optional[str]
    folder_id: Optional[int]  # Folder to which the file belongs
    content_type: Optional[str]
    description: Optional[str]


class DeleteFileDTO(BaseModel):
    id: int  # The ID of the file to delete


class FileListFilterDTO(BaseModel):
    folder_id: Optional[int] = None  # Filter by folder ID
    name_contains: Optional[str] = None  # Filter by part of the name


class FileListItemDTO(BaseModel):
    id: int
    name: str
    folder_id: int
    content_type: Optional[str]


class PaginationDTO(BaseModel):
    total: int
    page: int
    size: int


class FileListDTO(BaseModel):
    data: List[FileListItemDTO]
    pagination: PaginationDTO


class PresignedURLRequestDTO(BaseModel):
    file_id: int  # The ID of the file for which the presigned URL is needed


class PresignedURLResponseDTO(BaseModel):
    url: str  # The presigned URL to access the file
    expires_in: int  # Expiration time of the presigned URL (in seconds)


# Saving file
class FileUploadSaveDTO(BaseModel):
    name: str
    s3_key: str
    folder_id: int
    content_type: Optional[str] = None
    size: Optional[int] = None  # Optional file size in bytes
    description: Optional[str] = None
