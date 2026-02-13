from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class DomainDrawingCreateModel(BaseModel):
    """Domain model for creating drawings"""
    name: str
    file: Optional[str] = None  # File name (e.g., "F002.pdf")
    uploaded_file_id: Optional[str] = None  # Foreign key to files table
    page: Optional[int] = None
    extracted_type: Optional[str] = None  # Type extracted from processing (e.g., "Architecture")
    uploaded_drawing_type: Optional[str] = None  # English type (e.g., "design", "structure")
    job_id: Optional[str] = None  # Job foreign key

class DomainDrawingUpdateModel(BaseModel):
    """Domain model for updating drawings"""
    name: Optional[str] = None
    file: Optional[str] = None  # File name (e.g., "F002.pdf")
    uploaded_file_id: Optional[str] = None  # Foreign key to files table
    page: Optional[int] = None
    extracted_type: Optional[str] = None  # Type extracted from processing (e.g., "Architecture")
    uploaded_drawing_type: Optional[str] = None  # English type (e.g., "design", "structure")
    job_id: Optional[str] = None  # Job foreign key

class DomainDrawingResponseModel(BaseModel):
    """Domain model for responses"""
    id: str
    name: str
    file: Optional[str] = None  # File name (e.g., "F002.pdf")
    uploaded_file_id: Optional[str] = None  # Foreign key to files table
    page: Optional[int] = None
    extracted_type: Optional[str] = None  # Type extracted from processing (e.g., "Architecture")
    uploaded_drawing_type: Optional[str] = None  # English type (e.g., "design", "structure")
    job_id: Optional[str] = None  # Job foreign key
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DrawingDomain:
    """Domain entity for drawings"""

    def __init__(
        self,
        name: str,
        file: Optional[str] = None,
        uploaded_file_id: Optional[str] = None,
        page: Optional[int] = None,
        extracted_type: Optional[str] = None,
        uploaded_drawing_type: Optional[str] = None,
        job_id: Optional[str] = None,
    ):
        self.name = name
        self.file = file
        self.uploaded_file_id = uploaded_file_id
        self.page = page
        self.extracted_type = extracted_type
        self.uploaded_drawing_type = uploaded_drawing_type
        self.job_id = job_id


class DrawingModel(BaseModel):
    """Data model for drawings"""

    id: str
    name: str
    file: Optional[str] = None  # File name (e.g., "F002.pdf")
    uploaded_file_id: Optional[str] = None  # Foreign key to files table
    page: Optional[int] = None
    extracted_type: Optional[str] = None  # Type extracted from processing (e.g., "Architecture")
    uploaded_drawing_type: Optional[str] = None  # English type (e.g., "design", "structure")
    job_id: Optional[str] = None  # Job foreign key
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None

class DrawingModelWithContext(DrawingModel):
    """Data model for drawings with context (previous/next drawings)"""
    previous_drawing: Optional[DrawingModel] = None
    next_drawing: Optional[DrawingModel] = None


class SimpleFileData(BaseModel):
    """Simple file data for drawing response"""
    id: str
    fileName: str
    filePath: Optional[str] = None
    contentType: Optional[str] = None
    type: Optional[str] = None
    createdAt: Optional[datetime] = None
    updatedAt: Optional[datetime] = None
    name: Optional[str] = None


class SimpleBuildingData(BaseModel):
    """Simple building data for drawing response"""
    id: str
    name: str


class SimpleEquipmentData(BaseModel):
    """Simple equipment data for drawing response"""
    id: str
    name: str
    code: Optional[str] = None


class DomainDrawingExpandedResponseModel(BaseModel):
    """Domain expanded response model for drawings with full details"""
    id: str
    name: str
    file: Optional[str] = None
    uploaded_file_id: Optional[str] = None
    page: Optional[int] = None
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    job_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    buildings: List[SimpleBuildingData] = []
    equipments: List[SimpleEquipmentData] = []
    file_data: Optional[SimpleFileData] = None
    job_data: Optional[dict] = None
