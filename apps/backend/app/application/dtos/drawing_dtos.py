from datetime import datetime
from typing import TYPE_CHECKING, List, Optional

from pydantic import BaseModel, Field

from app.application.dtos.dto_helpers import field_str, field_uuid

from .base_response import ApplicationBaseResponse, ApplicationPaginationResponseDto

if TYPE_CHECKING:
    pass


class ApplicationDrawingCreateRequestDto(BaseModel):
    """Request DTO for creating a drawing"""
    name: str = field_str("The name of the drawing", "1st Floor Plan", ...)
    extractedType: Optional[str] = field_str("Type extracted from processing (Japanese)", "建築")
    file: Optional[str] = field_str("File name", "F002.pdf")
    uploadedFileId: Optional[str] = field_uuid("uploaded file")
    page: Optional[int] = Field(None, description="Page number in the PDF file", example=1)
    uploadedDrawingType: Optional[str] = field_str("English drawing type", "design")
    jobId: Optional[str] = field_uuid("job")


class ApplicationDrawingUpdateRequestDto(BaseModel):
    """Request DTO for updating a drawing"""
    name: Optional[str] = field_str("The name of the drawing", "1st Floor Plan")
    extractedType: Optional[str] = field_str("Type extracted from processing (Japanese)", "建築")
    file: Optional[str] = field_str("File name", "F002.pdf")
    uploadedFileId: Optional[str] = field_uuid("uploaded file")
    page: Optional[int] = Field(None, description="Page number in the PDF file", example=1)
    uploadedDrawingType: Optional[str] = field_str("English drawing type", "design")


class ApplicationDrawingResponseDto(ApplicationBaseResponse):
    """Response DTO for drawing data"""
    name: str
    file: Optional[str] = None
    uploadedFileId: Optional[str] = None
    page: Optional[int] = None
    extractedType: Optional[str] = None
    uploadedDrawingType: Optional[str] = None


class ApplicationDrawingListResponseDto(ApplicationPaginationResponseDto):
    """Paginated response DTO for drawing list"""
    items: List[ApplicationDrawingResponseDto]


class ApplicationDrawingWithContextResponseDto(ApplicationDrawingResponseDto):
    """Drawing response with context (previous/next drawings)"""
    previousDrawing: Optional[ApplicationDrawingResponseDto] = None
    nextDrawing: Optional[ApplicationDrawingResponseDto] = None

    class Config:
        populate_by_name = True

class ApplicationDrawingFilterDto(BaseModel):
    """DTO for filtering drawings"""
    search: Optional[str] = Field(None, description="Search by drawing name")
    type: Optional[str] = Field(None, description="Filter by drawing type")
    deleted: bool = Field(False, description="Include soft-deleted drawings")

    class Config:
        populate_by_name = True


class ApplicationDrawingPaginationDto(BaseModel):
    """DTO for paginating drawings"""
    page: int = Field(1, ge=1, description="Page number, starting from 1")
    countPerPage: int = Field(1000, ge=1, le=5000, description="Number of items per page")

    class Config:
        populate_by_name = True


class ApplicationDrawingListRequestDto(BaseModel):
    """DTO for requesting a list of drawings with pagination and filtering"""
    pagination: ApplicationDrawingPaginationDto = Field(default_factory=ApplicationDrawingPaginationDto)
    filter: ApplicationDrawingFilterDto

    class Config:
        populate_by_name = True


# Using the standardized ApplicationPaginationResponseDto
class ApplicationDrawingPaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationDrawingResponseDto]
):
    """Standardized paginated response for drawings"""

    class Config:
        populate_by_name = True


class ApplicationDrawingExportResponseDto(BaseModel):
    """Response DTO for drawing export"""
    job_id: str = field_uuid("Job ID")
    total_count: int = Field(..., description="Total number of drawings exported")
    drawings: List[ApplicationDrawingResponseDto] = Field(..., description="List of exported drawings")
    exported_at: datetime = Field(..., description="Timestamp when export was performed")

    class Config:
        populate_by_name = True


# Legacy classes for backward compatibility (can be removed if not used)
class DrawingCreateRequest(ApplicationDrawingCreateRequestDto):
    """Legacy class for backward compatibility"""
    pass


class DrawingUpdateRequest(ApplicationDrawingUpdateRequestDto):
    """Legacy class for backward compatibility"""
    pass


# Import the actual types at the end to avoid circular imports
