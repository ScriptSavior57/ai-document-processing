from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.domain.models.building_models import DomainBuildingSimpleResponseModel
from app.domain.models.generation_models import DomainGenerationResponseModel
from app.shared.types.enums import JobStatus


class DomainJobCreateModel(BaseModel):
    """Model for creating a new job"""
    name: str
    year_built: Optional[int] = None
    description: Optional[str] = None
    jvm_client_code: str
    client_name: str
    job_code: str


class DomainJobUpdateModel(BaseModel):
    """Model for updating an existing job"""
    id: str
    name: Optional[str] = None
    summary: Optional[str] = None
    description: Optional[str] = None
    year_built: Optional[int] = None
    jvm_client_code: Optional[str] = None
    client_name: Optional[str] = None
    job_code: Optional[str] = None


class DomainJobResponseModel(BaseModel):
    """Base domain job model that mirrors the DB model structure"""
    id: str
    name: str
    job_code: Optional[str] = None
    jvm_client_code: Optional[str] = None
    client_name: Optional[str] = None
    status: JobStatus
    year_built: Optional[int] = None
    description: Optional[str] = None
    summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None
    generations: Optional[List[DomainGenerationResponseModel]] = None


class DomainJobExpandResponseModel(DomainJobResponseModel):
    """Expanded job model with related entities"""
    buildings: Optional[List[DomainBuildingSimpleResponseModel]] = None


class DomainJobSearchModel(BaseModel):
    """Domain model for searching jobs."""

    search: Optional[str] = None
    page: int = 1
    count_per_page: int = 10
    user_id: Optional[str] = None
    deleted: bool = False

