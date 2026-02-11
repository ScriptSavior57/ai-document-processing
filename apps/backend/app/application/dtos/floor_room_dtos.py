from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.base_response import (
    ApplicationPaginationResponseDto,
)
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.floor_dtos import ApplicationFloorResponseDto
from app.application.dtos.room_dtos import ApplicationRoomExpandResponseDto


# Define schema for background image size
class BackgroundImageSizeDto(BaseModel):
    """Schema for background image size information"""
    width: float = Field(..., description="Image width in pixels")
    height: float = Field(..., description="Image height in pixels")


# Define schema for coordinate point
class CoordinatePointDto(BaseModel):
    """Schema for a coordinate point"""
    x: float = Field(..., description="X coordinate")
    y: float = Field(..., description="Y coordinate")


# Define schema for bounding box
class BoundingBoxDto(BaseModel):
    """Schema for bounding box information"""
    top_left: CoordinatePointDto = Field(..., description="Top left coordinate")
    bottom_right: CoordinatePointDto = Field(..., description="Bottom right coordinate")


class FloorRoomResponseDto(BaseModel):
    """Response DTO for floor-room relations (non-expanded) - NO floor/room objects"""
    id: str
    createdAt: datetime
    updatedAt: datetime
    deletedAt: Optional[datetime] = None
    floorId: str
    roomId: str
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as 1D array [x1,y1,x2,y2,...]")


class FloorRoomExpandResponseDto(BaseModel):
    """Expanded response DTO for floor-room relations - WITH floor/room objects"""
    id: str
    createdAt: datetime
    updatedAt: datetime
    deletedAt: Optional[datetime] = None
    floorId: str
    roomId: str
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as 1D array [x1,y1,x2,y2,...]")
    floor: Optional[ApplicationFloorResponseDto] = None
    room: Optional[ApplicationRoomExpandResponseDto] = None


class FloorRoomCreateRequestDto(BaseModel):
    """Request DTO for creating a floor-room relation"""
    floorId: str = field_uuid("floor")  # required
    roomId: str = field_uuid("room")  # required
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as 1D array [x1,y1,x2,y2,...]")


class FloorRoomUpdateRequestDto(BaseModel):
    """Request DTO for updating a floor-room relation"""
    floorId: str = field_uuid("floor")  # required
    roomId: str = field_uuid("room")  # required
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as 1D array [x1,y1,x2,y2,...]")


class FloorRoomFilterDto(BaseModel):
    """Filter DTO for floor-room relations"""
    floorId: Optional[str] = field_uuid("floor")
    roomId: Optional[str] = field_uuid("room")


# Pagination response DTOs
FloorRoomPaginationResponseDto = ApplicationPaginationResponseDto[FloorRoomResponseDto]
FloorRoomExpandPaginationResponseDto = ApplicationPaginationResponseDto[FloorRoomExpandResponseDto]
