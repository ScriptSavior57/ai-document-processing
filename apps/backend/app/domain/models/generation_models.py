from datetime import datetime
from typing import Optional

from pydantic import BaseModel  # type: ignore


class DomainGenerationModel(BaseModel):
    """Base domain generation model that mirrors the DB model structure"""
    id: Optional[str] = None
    job_id: str
    launched_at: Optional[datetime] = None
    batch_1_status: Optional[str] = None
    batch_1_updated_at: Optional[datetime] = None
    batch_2_status: Optional[str] = None
    batch_2_updated_at: Optional[datetime] = None
    batch_3_status: Optional[str] = None
    batch_3_updated_at: Optional[datetime] = None
    batch_4_status: Optional[str] = None
    batch_4_updated_at: Optional[datetime] = None
    batch_5_status: Optional[str] = None
    batch_5_updated_at: Optional[datetime] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainGenerationCreateModel(DomainGenerationModel):
    """Model for creating a new generation"""
    id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainGenerationUpdateModel(DomainGenerationModel):
    """Model for updating an existing generation"""
    job_id: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainGenerationResponseModel(DomainGenerationModel):
    """Model for generation responses"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class DomainGenerationFilterModel(BaseModel):
    """Model for filtering generations"""
    job_id: Optional[str] = None
