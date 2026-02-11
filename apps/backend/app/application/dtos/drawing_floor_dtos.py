from typing import Optional

from pydantic import BaseModel, Field

from app.application.dtos.base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_dtos import ApplicationDrawingResponseDto
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.floor_dtos import ApplicationFloorResponseDto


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


class DrawingFloorResponseDto(ApplicationBaseResponse):
    """Response DTO for drawing-floor relations"""
    drawingId: str = field_uuid("drawing")
    floorId: str = field_uuid("floor")
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(
        None, description="Background image dimensions"
    )
    backgroundImagePath: Optional[str] = Field(
        None,
        description="Path to the background image",
        examples=["P00001/extracted/drawings/thumbnails/drawing1.png"]
    )
    pointsPt: Optional[list] = Field(
        None,
        description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]"
    )
    bboxRelative: Optional[BoundingBoxDto] = Field(
        None,
        description="Bounding box in relative coordinates (0-1)"
    )


class DrawingFloorExpandResponseDto(ApplicationBaseResponse):
    """Expand Response DTO for drawing-floor relations with related entities"""
    drawingId: str = field_uuid("drawing")
    floorId: str = field_uuid("floor")
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(
        None, description="Background image dimensions"
    )
    backgroundImagePath: Optional[str] = Field(
        None,
        description="Path to the background image",
        examples=["P00001/extracted/drawings/thumbnails/drawing1.png"]
    )
    pointsPt: Optional[list] = Field(
        None,
        description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]"
    )
    bboxRelative: Optional[BoundingBoxDto] = Field(
        None,
        description="Bounding box in relative coordinates (0-1)"
    )
    drawing: Optional[ApplicationDrawingResponseDto] = None
    floor: Optional[ApplicationFloorResponseDto] = None


class DrawingFloorCreateRequestDto(BaseModel):
    """Request DTO for creating a drawing-floor relation"""
    drawingId: str = field_uuid("drawing")
    floorId: str = field_uuid("floor")
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(
        None, description="Background image dimensions"
    )
    backgroundImagePath: Optional[str] = Field(
        None,
        description="Path to the background image",
        examples=["P00001/extracted/drawings/thumbnails/drawing1.png"]
    )
    pointsPt: Optional[list] = Field(
        None,
        description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]"
    )
    bboxRelative: Optional[BoundingBoxDto] = Field(
        None,
        description="Bounding box in relative coordinates (0-1)"
    )


class DrawingFloorUpdateRequestDto(BaseModel):
    """Request DTO for updating a drawing-floor relation"""
    drawingId: Optional[str] = field_uuid("drawing")
    floorId: Optional[str] = field_uuid("floor")
    # New fields following Batch5 specification
    backgroundImageSize: Optional[BackgroundImageSizeDto] = Field(
        None, description="Background image dimensions"
    )
    backgroundImagePath: Optional[str] = Field(
        None,
        description="Path to the background image",
        examples=["P00001/extracted/drawings/thumbnails/drawing1.png"]
    )
    pointsPt: Optional[list] = Field(
        None,
        description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]"
    )
    bboxRelative: Optional[BoundingBoxDto] = Field(
        None,
        description="Bounding box in relative coordinates (0-1)"
    )


class DrawingFloorFilterDto(BaseModel):
    """Filter DTO for drawing-floor relations"""
    drawingId: Optional[str] = field_uuid("drawing")
    floorId: Optional[str] = field_uuid("floor")
    expand: Optional[bool] = Field(False, description="Whether to expand relationships")


# Use the generic ApplicationPaginationResponseDto from base_response.py
DrawingFloorPaginationResponseDto = ApplicationPaginationResponseDto[DrawingFloorExpandResponseDto]
