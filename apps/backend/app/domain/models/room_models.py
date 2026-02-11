from datetime import datetime
from typing import Optional

from pydantic import BaseModel  # type: ignore

from app.shared.types.enums import DrawingTypeEnum


class SimpleRoomResponseModel(BaseModel):
    """Simple room model for use in other domain models (like equipment-room relations)"""
    id: str
    name: str


class DomainRoomCreateModel(BaseModel):
    name: str
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None
    job_id: Optional[str] = None
    file_id: Optional[str] = None
    generation_id: Optional[str] = None
    floor_id: Optional[str] = None


class DomainRoomUpdateModel(BaseModel):
    id: str
    name: Optional[str] = None
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None
    job_id: Optional[str] = None
    file_id: Optional[str] = None
    generation_id: Optional[str] = None
    floor_id: Optional[str] = None


class DomainRoomResponseModel(BaseModel):
    id: str
    name: str
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None
    job_id: Optional[str] = None
    file_id: Optional[str] = None
    generation_id: Optional[str] = None
    floor_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    # Relationships could be added here when needed
    # Such as jobs, floors, etc. as dictionaries


class DomainRoomFilterModel(BaseModel):
    """Model for filtering rooms in queries"""
    search: Optional[str] = None
    job_id: Optional[str] = None
    floor_id: Optional[str] = None
    deleted: Optional[bool] = False
    # Removed expand parameter as it's no longer used in logic
