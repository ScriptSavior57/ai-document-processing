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


class DomainFloorRoomBase(BaseModel):
    """Base model for Floor Room Relation domain models"""
    floor_id: str
    room_id: str
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainFloorRoomCreateModel(DomainFloorRoomBase):
    """Model for creating a new Floor Room Relation"""
    pass


class DomainFloorRoomUpdateModel(BaseModel):
    """Model for updating an existing Floor Room Relation"""
    id: str
    floor_id: Optional[str] = None
    room_id: Optional[str] = None
    # New fields following Batch5 specification
    background_image_size: Optional[BackgroundImageSize] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainFloorRoomResponseModel(DomainFloorRoomBase):
    """Model for Floor Room Relation response"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class DomainFloorRoomExpandedModel(DomainFloorRoomResponseModel):
    """Expanded Floor Room Relation model with related entities"""
    floor: Optional[dict] = None
    room: Optional[dict] = None


class DomainFloorRoomFilterModel(BaseModel):
    """Model for filtering Floor Room Relations in queries"""
    floor_id: Optional[str] = None
    room_id: Optional[str] = None
