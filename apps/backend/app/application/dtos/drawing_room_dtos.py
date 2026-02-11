from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

from app.application.dtos.base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_dtos import ApplicationDrawingResponseDto
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.room_dtos import ApplicationRoomResponseDto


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


class DrawingRoomResponseDto(BaseModel):
    """Response DTO for drawing-room relations (non-expanded) - NO drawing/room objects"""
    id: str
    createdAt: datetime
    updatedAt: datetime
    deletedAt: Optional[datetime] = None
    drawingId: str
    roomId: str
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[BoundingBoxDto] = Field(None, description="Bounding box in relative coordinates (0-1)")


class DrawingRoomExpandResponseDto(DrawingRoomResponseDto):
    """Response DTO for drawing-room relations with expanded drawing and room objects"""
    drawing: Optional[ApplicationDrawingResponseDto] = None
    room: Optional[ApplicationRoomResponseDto] = None


class DrawingRoomCreateRequestDto(BaseModel):
    """Request DTO for creating a new drawing-room relation"""
    drawingId: str = field_uuid
    roomId: str = field_uuid
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[BoundingBoxDto] = Field(None, description="Bounding box in relative coordinates (0-1)")


class DrawingRoomUpdateRequestDto(BaseModel):
    """Request DTO for updating an existing drawing-room relation"""
    drawingId: Optional[str] = None
    roomId: Optional[str] = None
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(None, description="Background image dimensions")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[BoundingBoxDto] = Field(None, description="Bounding box in relative coordinates (0-1)")


class DrawingRoomFilterDto(BaseModel):
    """DTO for filtering drawing-room relations"""
    drawingId: Optional[str] = None
    roomId: Optional[str] = None
    roomName: Optional[str] = None


class DrawingRoomListResponse(ApplicationBaseResponse):
    """Response wrapper for drawing-room relation list"""
    pass


class DrawingRoomPaginationResponse(ApplicationPaginationResponseDto[DrawingRoomExpandResponseDto]):
    """Paginated response for drawing-room relations"""
    pass
