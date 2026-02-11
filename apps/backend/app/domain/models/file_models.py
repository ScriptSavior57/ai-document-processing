from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.shared.types.enums import DrawingTypeEnum


class DomainFileGetPresignedURLModel(BaseModel):
    id: str
    file_name: str
    content_type: str
    type: DrawingTypeEnum
    building_id: str
    generation_id: str
    floor_id: str
    room_id: str


class DomainFileSaveModel(BaseModel):
    id: Optional[str]
    file_name: str
    file_path: str
    content_type: str
    type: DrawingTypeEnum
    building_id: Optional[str] = None


class DomainFileCreateModel(BaseModel):
    id: str
    file_name: str
    content_type: str
    type: DrawingTypeEnum
    building_id: str
    generation_id: str
    floor_id: str
    room_id: str


class DomainFileUpdateModel(BaseModel):
    id: str
    file_name: Optional[str] = None
    file_path: Optional[str] = None
    content_type: Optional[str] = None
    type: Optional[DrawingTypeEnum] = None
    building_id: Optional[str] = None


class DomainFileResponseModel(BaseModel):
    id: str
    file_name: str
    file_path: str
    building_id: Optional[str] = None
    content_type: str
    type: DrawingTypeEnum
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class FileItem(BaseModel):
    """Domain model for a file item"""

    id: str
    filename: str
    file_path: str
    content_type: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

class FileUploadRequestDTO(BaseModel):
    filename: str

class FileResponseDTO(BaseModel):
    message: str
    filename: str
    s3_path: str

class DomainFileMetadataModel(BaseModel):
    id: str
    name: str
    path: str
    content_type: str
    type: DrawingTypeEnum

class DomainMetadataModel(BaseModel):
    project_id: str
    project_name: str
    building_id: List[str]
    files: List[DomainFileMetadataModel]
