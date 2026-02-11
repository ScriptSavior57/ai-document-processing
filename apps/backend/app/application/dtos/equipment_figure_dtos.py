from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from app.application.dtos.base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.equipment_dtos import ApplicationEquipmentResponseDto
from app.application.dtos.table_figure_dtos import ApplicationTableFigureResponseDto


class EquipmentTableFigureResponseDto(ApplicationBaseResponse):
    """Response DTO for equipment-table_figure relations"""
    equipmentId: str = field_uuid("equipment")
    tableFigureId: str = field_uuid("table_figure")
    backgroundImageSize: Optional[Dict[str, Any]] = Field(None, description="Size of the background image")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[Dict[str, Any]] = Field(None, description="Bounding box in relative coordinates")


class EquipmentTableFigureExpandResponseDto(ApplicationBaseResponse):
    """Response DTO for equipment-table_figure relations with expanded equipment and table_figure objects"""
    equipmentId: str = field_uuid("equipment")
    tableFigureId: str = field_uuid("table_figure")
    backgroundImageSize: Optional[Dict[str, Any]] = Field(None, description="Size of the background image")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[Dict[str, Any]] = Field(None, description="Bounding box in relative coordinates")
    equipment: Optional[ApplicationEquipmentResponseDto] = None
    tableFigure: Optional[ApplicationTableFigureResponseDto] = None


class EquipmentTableFigureCreateRequestDto(BaseModel):
    """Request DTO for creating a equipment-table_figure relation"""
    equipmentId: str = field_uuid("equipment")
    tableFigureId: str = field_uuid("table_figure")
    backgroundImageSize: Optional[Dict[str, Any]] = Field(None, description="Size of the background image")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[Dict[str, Any]] = Field(None, description="Bounding box in relative coordinates")


class EquipmentTableFigureUpdateRequestDto(BaseModel):
    """Request DTO for updating a equipment-table_figure relation"""
    equipmentId: Optional[str] = field_uuid("equipment")
    tableFigureId: Optional[str] = field_uuid("table_figure")
    backgroundImageSize: Optional[Dict[str, Any]] = Field(None, description="Size of the background image")
    backgroundImagePath: Optional[str] = Field(None, description="Path to the background image")
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")
    bboxRelative: Optional[Dict[str, Any]] = Field(None, description="Bounding box in relative coordinates")


class EquipmentTableFigureFilterDto(BaseModel):
    """Filter DTO for equipment-table_figure relations"""
    equipmentId: Optional[str] = field_uuid("equipment")
    tableFigureId: Optional[str] = field_uuid("table_figure")


# Use the generic ApplicationPaginationResponseDto from base_response.py
EquipmentTableFigurePaginationResponseDto = ApplicationPaginationResponseDto[EquipmentTableFigureExpandResponseDto]
