from typing import Optional

from pydantic import BaseModel, Field  # type: ignore

from app.application.dtos.base_response import (
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_dtos import ApplicationDrawingResponseDto
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.equipment_dtos import ApplicationEquipmentResponseDto


class DrawingEquipmentResponseDto(BaseModel):
    """Response DTO for drawing-equipment relations"""
    id: str = field_uuid("id")
    drawingId: str = field_uuid("drawing")
    equipmentId: str = field_uuid("equipment")

    # New fields from updated JSON structure
    backgroundImageSize: Optional[dict] = Field(None, description="Background image size information", example={
        "width": 2000.0,
        "height": 1414.0
    })
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image/thumbnail", example="P00000/extracted/drawings/thumbnails/uuid.png")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as a 1-dimensional number array", example=[270.913, 527.227, 302.963, 559.272])


class DrawingEquipmentExpandResponseDto(DrawingEquipmentResponseDto):
    """Expand DTO for drawing-equipment relations"""
    drawing: Optional[ApplicationDrawingResponseDto] = None
    equipment: Optional[ApplicationEquipmentResponseDto] = None


class DrawingEquipmentCreateRequestDto(BaseModel):
    """Request DTO for creating a drawing-equipment relation"""
    drawingId: str = field_uuid("drawing")
    equipmentId: str = field_uuid("equipment")

    # New fields from updated JSON structure
    backgroundImageSize: Optional[dict] = Field(None, description="Background image size information", example={
        "width": 2000.0,
        "height": 1414.0
    })
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image/thumbnail", example="P00000/extracted/drawings/thumbnails/uuid.png")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as a 1-dimensional number array", example=[270.913, 527.227, 302.963, 559.272])


class DrawingEquipmentUpdateRequestDto(BaseModel):
    """Request DTO for updating a drawing-equipment relation"""
    drawingId: str = field_uuid("drawing")
    equipmentId: str = field_uuid("equipment")

    # New fields from updated JSON structure
    backgroundImageSize: Optional[dict] = Field(None, description="Background image size information", example={
        "width": 2000.0,
        "height": 1414.0
    })
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image/thumbnail", example="P00000/extracted/drawings/thumbnails/uuid.png")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as a 1-dimensional number array", example=[270.913, 527.227, 302.963, 559.272])


class DrawingEquipmentPaginationResponseDto(ApplicationPaginationResponseDto):
    """Pagination response DTO for drawing-equipment relations"""
    items: list[DrawingEquipmentExpandResponseDto]


class DrawingEquipmentFilterDto(BaseModel):
    """Filter DTO for drawing-equipment relations"""
    drawingId: Optional[str] = field_uuid("drawing")
    equipmentId: Optional[str] = field_uuid("equipment")
