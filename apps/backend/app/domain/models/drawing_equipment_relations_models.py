from typing import List, Optional

from pydantic import BaseModel


class DomainDrawingEquipmentRelationsBase(BaseModel):
    """Base model for Drawing Equipment Relation domain models"""
    drawingId: str
    equipmentId: str

    # New fields from updated JSON structure
    background_image_size: Optional[dict] = None
    background_image_path: Optional[str] = None
    points_pt: Optional[list] = None


class DomainDrawingEquipmentRelationsCreateModel(DomainDrawingEquipmentRelationsBase):
    """Model for creating a new Drawing Equipment Relation"""
    pass


class DomainDrawingEquipmentRelationsUpdateModel(DomainDrawingEquipmentRelationsBase):
    """Model for updating an existing Drawing Equipment Relation"""
    id: str


class DomainDrawingEquipmentRelationsResponseModel(DomainDrawingEquipmentRelationsBase):
    """Model for Drawing Equipment Relation response"""
    id: str


class DomainDrawingEquipmentRelationsExpandedModel(DomainDrawingEquipmentRelationsResponseModel):
    """Expanded Drawing Equipment Relation model with related entities"""

    generation: Optional[dict] = None
    file: Optional[dict] = None
    equipments: List[dict] = []
    buildings: List[dict] = []


class DomainDrawingEquipmentRelationsFilterModel(BaseModel):
    """Model for filtering Drawing Equipment Relations in queries"""
    drawing_id: Optional[str] = None
    equipment_id: Optional[str] = None
    equipment_name: Optional[str] = None
