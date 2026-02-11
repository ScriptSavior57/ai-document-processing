import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import DrawingTypeEnum


class Floor(Base):
    __tablename__ = "floors"

    id = Column(CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    job_id = Column(CHAR(36), ForeignKey("jobs.id"), nullable=True)
    uploaded_drawing_type = Column(SQLAlchemyEnum(DrawingTypeEnum), nullable=True)  # enum: design | structure | electrical | mechanical | other

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Floor(id={self.id}, name='{self.name}', uploaded_drawing_type='{self.uploaded_drawing_type}')>"
