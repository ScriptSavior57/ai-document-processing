from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel

from app.domain.models.equipment_models import SimpleEquipmentResponseModel
from app.domain.models.room_models import SimpleRoomResponseModel


class DomainEquipmentRoomResponseModel(BaseModel):
    """Domain model for equipment-room relation response (snake_case)"""
    id: str
    equipment_id: str
    room_id: str
    background_image_size: Optional[Dict[str, Any]] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None
    bbox_relative: Optional[Dict[str, Any]] = None  # Deprecated - using points_pt instead
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class DomainEquipmentRoomExpandedModel(BaseModel):
    """Domain model for expanded equipment-room relation response (snake_case)"""
    id: str
    equipment_id: str
    room_id: str
    background_image_size: Optional[Dict[str, Any]] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None
    bbox_relative: Optional[Dict[str, Any]] = None  # Deprecated - using points_pt instead
    equipment: Optional[SimpleEquipmentResponseModel] = None
    room: Optional[SimpleRoomResponseModel] = None
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class DomainEquipmentRoomCreateModel(BaseModel):
    """Domain model for creating equipment-room relation (snake_case)"""
    equipment_id: str
    room_id: str
    background_image_size: Optional[Dict[str, Any]] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainEquipmentRoomUpdateModel(BaseModel):
    """Domain model for updating equipment-room relation (snake_case)"""
    id: str
    equipment_id: Optional[str] = None
    room_id: Optional[str] = None
    background_image_size: Optional[Dict[str, Any]] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainEquipmentRoomFilterModel(BaseModel):
    """Domain model for filtering equipment-room relations (snake_case)"""
    equipment_id: Optional[str] = None
    room_id: Optional[str] = None
