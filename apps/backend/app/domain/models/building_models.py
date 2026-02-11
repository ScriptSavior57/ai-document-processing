from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class DomainBuildingBase(BaseModel):
    name: str


class DomainBuildingCreateModel(DomainBuildingBase):
    pass


class DomainBuildingUpdateModel(DomainBuildingBase):
    id: str


class DomainBuildingSimpleResponseModel(DomainBuildingBase):
    id: str


class DomainBuildingResponseModel(DomainBuildingBase):
    id: str
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    jobs: Optional[List[dict]] = None
    # drawings: Optional[List[dict]] = None


class DomainBuildingFilterModel(BaseModel):
    """Model for filtering buildings in queries"""

    name: Optional[str] = None
    job_id: Optional[str] = None


class DomainBuildingPaginationModel(BaseModel):
    """Model for paginating building results"""

    page: int = 1
    count_per_page: int = 10
    total: Optional[int] = None
    total_pages: Optional[int] = None
