from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field

from app.application.dtos.base_response import (
    ApplicationBaseResponse,
    ApplicationPaginationResponseDto,
)
from app.application.dtos.drawing_dtos import ApplicationDrawingResponseDto
from app.application.dtos.dto_helpers import field_uuid
from app.application.dtos.table_figure_dtos import ApplicationTableFigureResponseDto


class DrawingTableFigureResponseDto(BaseModel):
    """Response DTO for drawing-table_figure relations (non-expanded) - NO drawing/table_figure objects"""
    id: str
    createdAt: datetime
    updatedAt: datetime
    deletedAt: Optional[datetime] = None
    drawingId: str
    tableFigureId: str
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")


class DrawingTableFigureExpandResponseDto(ApplicationBaseResponse):
    """Response DTO for drawing-table_figure relations (expanded with drawing and table_figure details)"""
    drawingId: str = field_uuid("drawing")
    tableFigureId: str = field_uuid("table_figure")
    drawing: Optional[ApplicationDrawingResponseDto] = None
    tableFigure: Optional[ApplicationTableFigureResponseDto] = None
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")


class DrawingTableFigureCreateRequestDto(BaseModel):
    """Request DTO for creating a drawing-table_figure relation"""
    drawingId: str = field_uuid("drawing")  # required
    tableFigureId: str = field_uuid("table_figure")  # required
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")


class DrawingTableFigureUpdateRequestDto(BaseModel):
    """Request DTO for updating a drawing-table_figure relation"""
    drawingId: Optional[str] = field_uuid("drawing")  # optional
    tableFigureId: Optional[str] = field_uuid("table_figure")  # optional
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    pointsPt: Optional[list] = Field(None, description="Points in pixel coordinates as array [x1, y1, x2, y2, x3, y3, ...]")


class DrawingTableFigureFilterDto(BaseModel):
    """Filter DTO for drawing-table_figure relations"""
    drawingId: Optional[str] = field_uuid("drawing")
    tableFigureId: Optional[str] = field_uuid("table_figure")
    tableFigureName: Optional[str] = None
    expand: Optional[bool] = Field(False, description="Whether to expand relationships")


# Alias for pagination response (non-expanded)
DrawingTableFigurePaginationResponseDto = ApplicationPaginationResponseDto[DrawingTableFigureResponseDto]

# Alias for pagination response (expanded)
DrawingTableFigureExpandPaginationResponseDto = ApplicationPaginationResponseDto[DrawingTableFigureExpandResponseDto]
