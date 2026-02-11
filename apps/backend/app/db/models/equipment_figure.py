import uuid

from sqlalchemy import JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base


# Define the ORM class first
class EquipmentFigure(Base):
    """Association table between equipments and table_figures with bbox information"""
    __tablename__ = "equipment_figure_relation"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    equipment_id = Column(CHAR(36), ForeignKey("equipments.id"), nullable=False)
    table_figure_id = Column(CHAR(36), ForeignKey("table_figures.id"), nullable=False)

    background_image_size = Column(JSON, nullable=True)
    background_image_path = Column(CHAR(255), nullable=True)
    points_pt = Column(JSON, nullable=True, comment="""
        Points in pixel coordinates as a 1-dimensional number array:
        [x1, y1, x2, y2, x3, y3, ...]
    """)

    # Relationships
    # Use lazy="noload" by default to prevent automatic loading and infinite loops
    # Only load explicitly when needed through joinedload() or selectinload()
    equipment = relationship("Equipment", lazy="noload", viewonly=True)
    table_figure = relationship("TableFigure", lazy="noload", viewonly=True)

    # Add unique constraint
    __table_args__ = (
        UniqueConstraint('equipment_id', 'table_figure_id', name='uq_equipment_figure'),
    )

# Get a reference to the existing table
EquipmentFigureRelation = EquipmentFigure.__table__
