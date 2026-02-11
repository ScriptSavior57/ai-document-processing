import uuid

from sqlalchemy import JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base


# Define the ORM class first
class FloorRoom(Base):
    """Association table between floors and rooms with bbox and thumbnail information"""
    __tablename__ = "floor_room_relation"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    floor_id = Column(CHAR(36), ForeignKey("floors.id"), nullable=False)
    room_id = Column(CHAR(36), ForeignKey("rooms.id"), nullable=False)

    # New JSON fields following Batch5 specification
    background_image_size = Column(JSON, nullable=True, comment='Background image size information with width and height')
    background_image_path = Column(CHAR(255), nullable=True, comment='Path to the background image/thumbnail')
    points_pt = Column(JSON, nullable=True, comment="""
        Points in pixel coordinates as a 1-dimensional number array:
        [x1, y1, x2, y2, x3, y3, ...]
    """)

    # Add relationships for joins when expand is requested
    # Use lazy="noload" by default to prevent automatic loading and infinite loops
    # Only load explicitly when needed through joinedload() or selectinload()
    floor = relationship("Floor", lazy="noload", viewonly=True)
    room = relationship("Room", lazy="noload", viewonly=True)

    # Add unique constraint
    __table_args__ = (
        UniqueConstraint('floor_id', 'room_id', name='uq_floor_room'),
    )

# Get a reference to the existing table
FloorRoomRelation = FloorRoom.__table__
