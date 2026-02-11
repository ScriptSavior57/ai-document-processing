from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel  # type: ignore

from app.shared.types.enums import UserRole


# Forward reference for job details
class JobDetail(BaseModel):
    """Simple job detail for expanded user responses"""
    id: str
    name: str

    class Config:
        populate_by_name = True


# Alias for backward compatibility
ProjectDetail = JobDetail


class DomainUserModel(BaseModel):
    """Base domain user model that mirrors the DB model structure"""
    id: Optional[str] = None
    first_name: str
    last_name: str
    email_address: str
    password: str
    role: UserRole
    job_ids: List[str] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainUserCreateModel(DomainUserModel):
    """Model for creating a new user"""
    id: Optional[str] = None
    job_ids: List[str] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainUserSearchModel(BaseModel):
    """Domain model for searching users."""

    search: Optional[str] = None
    page: int = 1
    count_per_page: int = 10
    limit: Optional[int] = None
    offset: Optional[int] = None


class DomainUserUpdateModel(DomainUserModel):
    """Model for updating an existing user"""
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email_address: Optional[str] = None
    password: Optional[str] = None
    role: Optional[UserRole] = None
    job_ids: Optional[List[str]] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None


class DomainUserResponseModel(DomainUserModel):
    """Model for user responses with optional expanded job details"""
    id: str
    created_at: datetime
    updated_at: datetime
    jobs: Optional[List[JobDetail]] = None  # Optional expanded job details




class DomainUserBatchUpdateModel(BaseModel):
    """Domain model for batch updating users."""

    user_ids: List[str]
    role: Optional[UserRole] = None
    job_ids: Optional[List[str]] = None


class DomainAuthModel(BaseModel):
    """Model for authentication"""
    id: str
    email_address: str
    role: UserRole
