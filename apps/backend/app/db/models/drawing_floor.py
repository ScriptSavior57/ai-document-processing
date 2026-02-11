import uuid

from sqlalchemy import JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base


# Define the ORM class first
class DrawingFloor(Base):
    """Association table between drawings and floors"""
    __tablename__ = "drawing_floor_relation"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    drawing_id = Column(CHAR(36), ForeignKey("drawings.id"), nullable=False)
    floor_id = Column(CHAR(36), ForeignKey("floors.id"), nullable=False)

    # New JSON fields following Batch5 specification
    background_image_size = Column(JSON, nullable=True, comment='Background image size information with width and height')
    background_image_path = Column(CHAR(255), nullable=True, comment='Path to the background image/thumbnail')
    points_pt = Column(JSON, nullable=True, comment="""
        Points in pixel coordinates as a 1-dimensional number array:
        [x1, y1, x2, y2, x3, y3, ...]
    """)

    # TODO: Add relationships once Drawing and Floor models are updated
    # drawing = relationship("Drawing", back_populates="drawing_floors")
    # floor = relationship("Floor", back_populates="drawing_floors")

    # Add unique constraint to prevent duplicate relations
    __table_args__ = (
        UniqueConstraint('drawing_id', 'floor_id', name='uq_drawing_floor'),
    )

# Get a reference to the existing table
DrawingFloorRelation = DrawingFloor.__table__
