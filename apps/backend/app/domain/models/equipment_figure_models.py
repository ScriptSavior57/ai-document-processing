from datetime import datetime
from typing import Optional

from pydantic import BaseModel


class DomainEquipmentFigureBase(BaseModel):
    """Base model for Equipment Figure Relation domain models"""
    equipment_id: str
    table_figure_id: str
    background_image_size: Optional[dict]
    background_image_path: Optional[str]
    points_pt: Optional[list]  # Points as array [x1, y1, x2, y2, x3, y3, ...]
    bbox_relative: Optional[dict]


class DomainEquipmentFigureCreateModel(DomainEquipmentFigureBase):
    """Model for creating a new Equipment Figure Relation"""
    pass


class DomainEquipmentFigureUpdateModel(BaseModel):
    """Model for updating an existing Equipment Figure Relation"""
    id: str
    equipment_id: Optional[str] = None
    table_figure_id: Optional[str] = None
    background_image_size: Optional[dict] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainEquipmentFigureResponseModel(DomainEquipmentFigureBase):
    """Model for Equipment Figure Relation response"""
    id: str
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime] = None


class DomainEquipmentFigureExpandedModel(DomainEquipmentFigureResponseModel):
    """Expanded Equipment Figure Relation model with related entities"""
    equipment: Optional[dict] = None
    table_figure: Optional[dict] = None


class DomainEquipmentFigureFilterModel(BaseModel):
    """Model for filtering Equipment Figure Relations in queries"""
    equipment_id: Optional[str] = None
    table_figure_id: Optional[str] = None
