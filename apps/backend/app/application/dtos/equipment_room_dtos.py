from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel

from app.application.dtos.base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.equipment_dtos import (
    ApplicationEquipmentResponseDto,
)
from app.application.dtos.room_dtos import (
    ApplicationRoomExpandResponseDto,
)


class ApplicationEquipmentRoomResponseDto(BaseModel):
    """Response DTO for eq-room relations (non-expanded) - NO equipment/room objects"""
    id: str
    createdAt: datetime
    updatedAt: datetime
    deletedAt: Optional[datetime] = None
    equipmentId: str
    roomId: str
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = None
    bboxRelative: Optional[Dict[str, Any]] = None


class ApplicationEquipmentRoomExpandResponseDto(ApplicationBaseResponse):
    """Response DTO for equipment-room relations (expanded with equipment and room details)"""
    equipmentId: str = field_uuid("equipment")
    roomId: str = field_uuid("room")
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = None
    bboxRelative: Optional[Dict[str, Any]] = None
    equipment: Optional[ApplicationEquipmentResponseDto] = None
    room: Optional[ApplicationRoomExpandResponseDto] = None


class ApplicationEquipmentRoomCreateRequestDto(BaseModel):
    """Request DTO for creating a equipment-room relation"""
    equipmentId: str = field_uuid("equipment")  # required
    roomId: str = field_uuid("room")  # required
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = None
    bboxRelative: Optional[Dict[str, Any]] = None


class ApplicationEquipmentRoomUpdateRequestDto(BaseModel):
    """Request DTO for updating a equipment-room relation"""
    equipmentId: Optional[str] = field_uuid("equipment")  # optional
    roomId: Optional[str] = field_uuid("room")  # optional
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = None
    bboxRelative: Optional[Dict[str, Any]] = None


class ApplicationEquipmentRoomFilterDto(BaseModel):
    """Filter DTO for equipment-room relations"""
    equipmentId: Optional[str] = field_uuid("equipment")
    roomId: Optional[str] = field_uuid("room")


# Alias for pagination response (non-expanded)
ApplicationEquipmentRoomPaginationResponseDto = ApplicationPaginationResponseDto[ApplicationEquipmentRoomResponseDto]

# Alias for pagination response (expanded)
ApplicationEquipmentRoomExpandedPaginationResponseDto = ApplicationPaginationResponseDto[ApplicationEquipmentRoomExpandResponseDto]
