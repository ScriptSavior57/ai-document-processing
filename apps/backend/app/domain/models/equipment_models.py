from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class SimpleEquipmentResponseModel(BaseModel):
    id: str
    name: str


class DomainEquipmentCreateModel(BaseModel):
    name: str
    status: Optional[str] = "Available"
    code: Optional[str] = None
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    file_id: Optional[str] = None
    job_id: Optional[str] = None
    generation_id: Optional[str] = None
    table_figure_id: Optional[str] = None
    room_id: Optional[str] = None


class DomainEquipmentUpdateModel(BaseModel):
    id: str
    name: Optional[str] = None
    status: Optional[str] = None
    code: Optional[str] = None
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    file_id: Optional[str] = None
    job_id: Optional[str] = None
    generation_id: Optional[str] = None
    table_figure_id: Optional[str] = None
    room_id: Optional[str] = None


class DomainEquipmentResponseModel(BaseModel):
    id: str
    name: str
    status: Optional[str] = None
    code: Optional[str] = None
    extracted_type: Optional[str] = None
    uploaded_drawing_type: Optional[str] = None
    file_id: Optional[str] = None
    job_id: Optional[str] = None
    generation_id: Optional[str] = None
    table_figure_id: Optional[str] = None
    room_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class DomainEquipmentFilterModel(BaseModel):
    search: Optional[str] = None
    status: Optional[str] = None
    code: Optional[str] = None
    job_id: Optional[str] = None
    generation_id: Optional[str] = None
    table_figure_id: Optional[str] = None
    room_id: Optional[str] = None
    deleted: Optional[bool] = False


class DomainEquipmentPaginationModel(BaseModel):
    page: int = 1
    count_per_page: int = 10
    total: Optional[int] = None
    total_pages: Optional[int] = None
