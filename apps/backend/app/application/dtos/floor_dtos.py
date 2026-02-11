from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_str, field_uuid
from app.shared.types.enums import DrawingTypeEnum

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from .job_dtos import ApplicationJobSimpleResponseDto

# Removed FileSimpleResponseDto and GenerationSimpleResponseDto
# as they are not used in the Floor API


class ApplicationFloorCreateRequestDto(BaseModel):
    """Request DTO for creating a floor"""
    name: str = field_str("The name of the floor", "1st Floor", ...)
    jobId: Optional[str] = field_uuid("job")
    uploadedDrawingType: Optional[DrawingTypeEnum] = Field(None, description="Uploaded drawing type")


class ApplicationFloorUpdateRequestDto(BaseModel):
    """Request DTO for updating a floor"""
    name: Optional[str] = field_str("The name of the floor", "1st Floor")
    jobId: Optional[str] = field_uuid("job")
    uploadedDrawingType: Optional[DrawingTypeEnum] = Field(None, description="Uploaded drawing type")


class ApplicationFloorSoftDeleteRequestDto(BaseModel):
    """DTO for requesting a soft delete operation on a floor."""

    pass  # No fields needed, the ID is passed in the URL


class ApplicationFloorResponseDto(ApplicationBaseResponse):
    """Response DTO for floor data"""
    name: str
    jobId: Optional[str] = None
    uploadedDrawingType: Optional[DrawingTypeEnum] = None


class ApplicationFloorFilterDto(BaseModel):
    """DTO for filtering floors"""
    search: Optional[str] = Field(None, description="Search by floor name")
    jobId: Optional[str] = Field(None, description="Filter by job ID")
    uploadedDrawingType: Optional[DrawingTypeEnum] = Field(None, description="Filter by drawing type")
    deleted: bool = Field(False, description="Include soft-deleted floors")
    expand: bool = Field(False, description="Include expanded data")

    class Config:
        populate_by_name = True


# Removed ApplicationFloorPaginationDto as pagination is handled via query parameters


class ApplicationFloorListRequestDto(BaseModel):
    """DTO for requesting a list of floors with pagination and filtering"""
    # pagination: ApplicationFloorPaginationDto = Field(default_factory=ApplicationFloorPaginationDto)
    page: int = Field(1, ge=1, description="Page number, starting from 1")
    countPerPage: int = Field(1000, ge=1, le=5000, description="Number of items per page")
    filter: ApplicationFloorFilterDto

    class Config:
        populate_by_name = True


class ApplicationFloorExpandedResponseDto(ApplicationFloorResponseDto):
    """DTO for returning a floor with related entities."""

    job: Optional[ApplicationJobSimpleResponseDto] = None


class ApplicationFloorPaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationFloorExpandedResponseDto]
):
    """Standardized paginated response for floors with expand capability"""

    class Config:
        populate_by_name = True


class ApplicationFloorExportResponseDto(BaseModel):
    """Response DTO for floor export"""
    job_id: str = field_uuid("Job ID")
    total_count: int = Field(..., description="Total number of floors exported")
    floors: List[ApplicationFloorResponseDto] = Field(..., description="List of exported floors")
    exported_at: datetime = Field(..., description="Timestamp when export was performed")

    class Config:
        populate_by_name = True


# Demo examples for documentation
floor_create_request_example = {
    "name": "Ground Floor",
    "uploadedDrawingType": "design",
    "jobId": "550e8400-e29b-41d4-a716-446655440000"
}

floor_update_request_example = {
    "name": "First Floor",
    "uploadedDrawingType": "design",
}

floor_response_example = {
    "id": "123e4567-e89b-12d3-a456-426614174000",
    "name": "Ground Floor",
    "uploadedDrawingType": "design",
    "jobId": "550e8400-e29b-41d4-a716-446655440000",
    "createdAt": "2023-01-01T00:00:00Z",
    "updatedAt": "2023-01-01T00:00:00Z",
    "deletedAt": None
}
