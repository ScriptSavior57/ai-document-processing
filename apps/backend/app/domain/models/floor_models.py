from datetime import datetime
from typing import Optional

from pydantic import BaseModel

from app.shared.types.enums import DrawingTypeEnum


class DomainFloorModel(BaseModel):
    """Base domain floor model that mirrors the DB model structure"""
    id: Optional[str] = None
    name: str
    job_id: str  # Required job foreign key
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainFloorCreateModel(BaseModel):
    """Model for creating a new floor"""
    name: str
    job_id: str  # Required job foreign key
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None


class DomainFloorUpdateModel(BaseModel):
    """Model for updating an existing floor"""
    name: Optional[str] = None
    job_id: Optional[str] = None  # Optional for updates
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None


class DomainFloorResponseModel(DomainFloorModel):
    """Model for floor responses"""
    id: str
    created_at: datetime
    updated_at: datetime


class DomainFloorFilterModel(BaseModel):
    """Model for filtering floors"""
    search: Optional[str] = None
    job_id: Optional[str] = None  # Filter by job
    uploaded_drawing_type: Optional[DrawingTypeEnum] = None  # Filter by drawing type
    deleted: Optional[bool] = False
    # Removed expand parameter as it's no longer used in logic


# Removed JobSimpleResponseModel and FloorExpandedResponseModel
# as expand functionality is no longer used
