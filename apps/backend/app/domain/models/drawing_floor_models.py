from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# Define schema for background image size
class BackgroundImageSize(BaseModel):
    """Schema for background image size information"""
    width: float = Field(..., description="Image width in pixels")
    height: float = Field(..., description="Image height in pixels")


# Define schema for coordinate point
class CoordinatePoint(BaseModel):
    """Schema for a coordinate point"""
    x: float = Field(..., description="X coordinate")
    y: float = Field(..., description="Y coordinate")


# Define schema for bounding box
class BoundingBox(BaseModel):
    """Schema for bounding box information"""
    top_left: CoordinatePoint = Field(..., description="Top left coordinate")
    bottom_right: CoordinatePoint = Field(..., description="Bottom right coordinate")


class DomainDrawingFloorBase(BaseModel):
    """Base model for Drawing Floor Relation domain models"""
    drawing_id: str
    floor_id: str
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None  # Points as array [x1, y1, x2, y2, x3, y3, ...]
    bbox_relative: Optional[BoundingBox] = None


class DomainDrawingFloorCreateModel(DomainDrawingFloorBase):
    """Model for creating a new Drawing Floor Relation"""
    pass


class DomainDrawingFloorUpdateModel(BaseModel):
    """Model for updating an existing Drawing Floor Relation"""
    id: str
    drawing_id: Optional[str] = None
    floor_id: Optional[str] = None
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None  # Points as array [x1, y1, x2, y2, x3, y3, ...]
    bbox_relative: Optional[BoundingBox] = None


class DomainDrawingFloorResponseModel(DomainDrawingFloorBase):
    """Model for Drawing Floor Relation response"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Removed DomainDrawingFloorExpandedModel as expand functionality is no longer used
# Use DomainDrawingFloorResponseModel directly


class DomainDrawingFloorFilterModel(BaseModel):
    """Model for filtering Drawing Floor Relations in queries"""
    drawing_id: Optional[str] = None
    floor_id: Optional[str] = None
