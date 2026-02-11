from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_str, field_uuid

from .base_response import ApplicationBaseResponse, ApplicationPaginationMetaDto

if TYPE_CHECKING:
    pass


class ApplicationEquipmentCreateRequestDto(BaseModel):
    name: str = field_str("The name of the equipment", "Equipment 1", ...)
    status: str = "Available"
    code: Optional[str] = None
    extractedType: Optional[str] = None
    uploadedDrawingType: Optional[str] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    tableFigureId: Optional[str] = field_uuid("table_figure")
    roomId: Optional[str] = field_uuid("room")


class ApplicationEquipmentUpdateRequestDto(BaseModel):
    name: Optional[str] = field_str("The name of the equipment", "Equipment 1", ...)
    status: Optional[str] = None
    code: Optional[str] = None
    extractedType: Optional[str] = None
    uploadedDrawingType: Optional[str] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    tableFigureId: Optional[str] = field_uuid("table_figure")
    roomId: Optional[str] = field_uuid("room")


class ApplicationEquipmentSoftDeleteRequestDto(BaseModel):
    """Empty DTO for soft delete requests"""

    pass


class ApplicationSimpleEquipmentResponseDto(BaseModel):
    id: str
    name: str

class ApplicationEquipmentResponseDto(ApplicationBaseResponse):
    # id: str
    name: str = field_str("The name of the equipment", "Equipment 1")
    status: str
    code: Optional[str] = None
    extractedType: Optional[str] = None
    uploadedDrawingType: Optional[str] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    tableFigureId: Optional[str] = field_uuid("table_figure")
    roomId: Optional[str] = field_uuid("room")
    # createdAt: datetime
    # updatedAt: datetime
    # deletedAt: Optional[datetime] = None


class ApplicationEquipmentFilterDto(BaseModel):
    """DTO for filtering equipments."""

    search: Optional[str] = None
    status: Optional[str] = None
    code: Optional[str] = None
    jobId: Optional[str] = None
    generationId: Optional[str] = None
    tableFigureId: Optional[str] = None
    roomId: Optional[str] = None
    deleted: Optional[bool] = Field(False, description="Whether to include deleted items")


class ApplicationEquipmentPaginationDto(BaseModel):
    """DTO for paginating equipments."""

    page: int = Field(1, ge=1, description="Page number, starting from 1")
    countPerPage: int = Field(10, ge=1, le=100, description="Number of items per page")
    total: Optional[int] = None
    totalPages: Optional[int] = None


class ApplicationEquipmentListRequestDto(BaseModel):
    """DTO for requesting a list of equipments with pagination and filtering."""

    pagination: ApplicationEquipmentPaginationDto = Field(
        default_factory=ApplicationEquipmentPaginationDto
    )
    filter: Optional[ApplicationEquipmentFilterDto] = None


class ApplicationEquipmentPaginatedResponseDto(BaseModel):
    """DTO for paginated response with metadata."""

    items: List[ApplicationEquipmentResponseDto]
    meta: ApplicationPaginationMetaDto


class ApplicationEquipmentExportResponseDto(BaseModel):
    """Response DTO for equipment export"""
    job_id: str = field_uuid("Job ID")
    total_count: int = Field(..., description="Total number of equipments exported")
    equipments: List[ApplicationEquipmentResponseDto] = Field(..., description="List of exported equipments")
    exported_at: datetime = Field(..., description="Timestamp when export was performed")

    class Config:
        populate_by_name = True


# Avoid circular imports by importing at the end
