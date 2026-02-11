from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.dto_helpers import field_str, field_uuid
from app.application.dtos.job_dtos import ApplicationJobResponseDto
from app.shared.types.enums import DrawingTypeEnum

from .base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)


class ApplicationRoomCreateRequestDto(BaseModel):
    name: str = field_str("The name of the ***room***", "Room 1", ...)
    uploadedDrawingType: Optional[DrawingTypeEnum] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: str = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    drawingId: Optional[str] = field_uuid("drawing")
    # floorId: Optional[str] = field_uuid("floor")

    class Config:
        populate_by_name = True


class ApplicationRoomUpdateRequestDto(BaseModel):
    name: Optional[str] = field_str("The name of the ***room***", "Room 1")
    uploadedDrawingType: Optional[DrawingTypeEnum] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    # floorId: Optional[str] = field_uuid("floor")

    class Config:
        populate_by_name = True


class ApplicationRoomResponseDto(ApplicationBaseResponse):
    name: str = field_str("The name of the ***room***", "Room 1", ...)
    uploadedDrawingType: Optional[DrawingTypeEnum] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    # floorId: Optional[str] = field_uuid("floor")

    class Config:
        populate_by_name = True


# Removed ApplicationSimpleRoomResponseDto as it's not used in the Room API


class ApplicationRoomExpandResponseDto(ApplicationBaseResponse):
    name: str = field_str("The name of the ***room***", "Room 1", ...)
    uploadedDrawingType: Optional[DrawingTypeEnum] = None
    fileId: Optional[str] = field_uuid("file")
    jobId: Optional[str] = field_uuid("job")
    generationId: Optional[str] = field_uuid("generation")
    # floorId: Optional[str] = field_uuid("floor")
    job: Optional[ApplicationJobResponseDto] = None

    class Config:
        populate_by_name = True


# Removed ApplicationRoomPaginationDto as pagination is handled via query parameters


class ApplicationRoomFilterDto(BaseModel):
    """DTO for filtering rooms"""

    search: Optional[str] = None
    jobId: Optional[str] = None
    # floorId: Optional[str] = None
    deleted: Optional[bool] = Field(False, description="Whether to include deleted items")
    expand: Optional[bool] = Field(False, description="Whether to expand relationships")

    class Config:
        populate_by_name = True


class ApplicationRoomListRequestDto(BaseModel):
    """DTO for requesting a list of rooms with pagination and filtering"""

    page: int = Field(1, ge=1, description="Page number")
    countPerPage: int = Field(1000, ge=1, le=5000, description="Number of items per page")
    filter: Optional[ApplicationRoomFilterDto] = None

    class Config:
        populate_by_name = True


class ApplicationRoomPaginatedResponseDto(
    ApplicationPaginationResponseDto[ApplicationRoomExpandResponseDto]
):
    """Standardized paginated response for rooms with expand capability"""

    class Config:
        populate_by_name = True


class ApplicationRoomExportResponseDto(BaseModel):
    """Response DTO for room export"""
    job_id: str = field_uuid("Job ID")
    total_count: int = Field(..., description="Total number of rooms exported")
    rooms: List[ApplicationRoomResponseDto] = Field(..., description="List of exported rooms")
    exported_at: datetime = Field(..., description="Timestamp when export was performed")

    class Config:
        populate_by_name = True
