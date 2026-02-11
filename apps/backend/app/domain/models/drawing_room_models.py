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


class DomainDrawingRoomBase(BaseModel):
    """Base model for Drawing Room Relation domain models"""
    drawing_id: str
    room_id: str
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None
    bbox_relative: Optional[BoundingBox] = None  # Deprecated - using points_pt instead


class DomainDrawingRoomCreateModel(DomainDrawingRoomBase):
    """Model for creating a new Drawing Room Relation"""
    pass


class DomainDrawingRoomUpdateModel(BaseModel):
    """Model for updating an existing Drawing Room Relation"""
    id: str
    drawing_id: Optional[str] = None
    room_id: Optional[str] = None
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainDrawingRoomResponseModel(DomainDrawingRoomBase):
    """Model for Drawing Room Relation response"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DomainDrawingRoomExpandedModel(DomainDrawingRoomResponseModel):
    """Expanded Drawing Room Relation model with related entities"""
    drawing: Optional[dict] = None
    room: Optional[dict] = None


class DomainDrawingRoomFilterModel(BaseModel):
    """Model for filtering Drawing Room Relations in queries"""
    drawing_id: Optional[str] = None
    room_id: Optional[str] = None
    room_name: Optional[str] = None
