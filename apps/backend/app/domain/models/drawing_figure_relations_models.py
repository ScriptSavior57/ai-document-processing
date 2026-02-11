from typing import Any, Dict, Optional

from pydantic import BaseModel


class DomainDrawingFigureRelationsBase(BaseModel):
    """Base model for Drawing-Figure Relation domain models"""
    drawingId: str
    tableFigureId: str
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    points_pt: Optional[list] = None  # Points as array [x1, y1, x2, y2, x3, y3, ...]


class DomainDrawingFigureRelationsCreateModel(DomainDrawingFigureRelationsBase):
    """Model for creating a new Drawing-Figure Relation"""
    pass


class DomainDrawingFigureRelationsUpdateModel(DomainDrawingFigureRelationsBase):
    """Model for updating a Drawing-Figure Relation"""
    id: str
    drawingId: Optional[str] = None
    tableFigureId: Optional[str] = None
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    points_pt: Optional[list] = None  # Points as array [x1, y1, x2, y2, x3, y3, ...]


class DomainDrawingFigureRelationsResponseModel(BaseModel):
    """Model for Drawing-Figure Relation responses"""
    id: str
    drawingId: str
    tableFigureId: str
    # New fields
    backgroundImageSize: Optional[Dict[str, Any]] = None
    backgroundImagePath: Optional[str] = None
    points_pt: Optional[list] = None  # Points as array [x1, y1, x2, y2, x3, y3, ...]


# Removed DomainDrawingFigureRelationsExpandedModel as expand functionality is no longer used
# Use DomainDrawingFigureRelationsResponseModel directly


class DomainDrawingFigureRelationsFilterModel(BaseModel):
    """Model for filtering Drawing-Figure Relations in queries"""
    drawingId: Optional[str] = None
    tableFigureId: Optional[str] = None
    tableFigureName: Optional[str] = None
