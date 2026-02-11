import uuid

from sqlalchemy import JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base


# Define the ORM class first
class EquipmentRoom(Base):
    """Association table between equipments and rooms with bbox and thumbnail information"""
    __tablename__ = "equipment_room_relation"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    equipment_id = Column(CHAR(36), ForeignKey("equipments.id"), nullable=False)
    room_id = Column(CHAR(36), ForeignKey("rooms.id"), nullable=False)

    background_image_size = Column(JSON, nullable=True, comment="""
        Background image size information in the format:
        {
            "width": 2000.0,
            "height": 1414.0
        }
    """)
    background_image_path = Column(CHAR(255), nullable=True, comment="Path to the background image/thumbnail (e.g., 'P00000/extracted/drawings/thumbnails/uuid.png')")
    points_pt = Column(JSON, nullable=True, comment="""
        Points in pixel coordinates as a 1-dimensional number array:
        [x1, y1, x2, y2, x3, y3, ...]
    """)

    # Add relationships for joins when expand is requested
    # Use lazy="noload" by default to prevent automatic loading and infinite loops
    # Only load explicitly when needed through joinedload() or selectinload()
    equipment = relationship("Equipment", lazy="noload", viewonly=True)
    room = relationship("Room", lazy="noload", viewonly=True)

    # Add unique constraint
    __table_args__ = (
        UniqueConstraint('equipment_id', 'room_id', name='uq_equipment_room'),
    )

# Get a reference to the existing table
EquipmentRoomRelation = EquipmentRoom.__table__
