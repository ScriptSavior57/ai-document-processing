import uuid
from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, ForeignKey, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import DrawingTypeEnum


class TableFigure(Base):
    __tablename__ = "table_figures"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)
    extracted_type = Column(String(100), nullable=True)  # Extracted type (e.g., "Legend")
    uploaded_drawing_type = Column(SQLAlchemyEnum(DrawingTypeEnum), nullable=True)  # enum type

    # JSON fields to store table_figure data
    columns = Column(JSON, nullable=True)  # List of column headers
    column_with_code = Column(String(100), nullable=True)  # Column containing codes (can be null)
    records = Column(JSON, nullable=True)  # Table records with cells (can be empty array)
    job_id = Column(CHAR(36), ForeignKey("jobs.id"), nullable=True)
    generation_id = Column(CHAR(36), ForeignKey("generations.id"), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<TableFigure(id={self.id}, name='{self.name}', extracted_type='{self.extracted_type}')>"
