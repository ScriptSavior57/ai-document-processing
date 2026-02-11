import uuid

from sqlalchemy import JSON, Column, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base


# Define the ORM class first
class DrawingFigure(Base):
    __tablename__ = "drawing_figure_relation"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    drawing_id = Column(CHAR(36), ForeignKey("drawings.id"), nullable=False)
    table_figure_id = Column(CHAR(36), ForeignKey("table_figures.id"), nullable=False)

    # Background image information
    background_image_size = Column(JSON, nullable=True, comment="""
        Background image size in the format:
        {
            "width": 2000,
            "height": 1414
        }
    """)
    background_image_path = Column(CHAR(255), nullable=True, comment='Path to the background image')

    # Points in pixel coordinates (1-dimensional array)
    points_pt = Column(JSON, nullable=True, comment="""
        Points in pixel coordinates as a 1-dimensional number array:
        [x1, y1, x2, y2, x3, y3, ...]
    """)

    # Add unique constraint
    __table_args__ = (
        UniqueConstraint('drawing_id', 'table_figure_id', name='uq_drawing_figure'),
    )

# Get a reference to the existing table
DrawingFigureRelation = DrawingFigure.__table__
