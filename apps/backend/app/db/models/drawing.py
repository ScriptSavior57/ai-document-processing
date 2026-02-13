import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import DrawingTypeEnum


class Drawing(Base):
    __tablename__ = "drawings"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)
    file = Column(String(255), nullable=True)  # File name (e.g., "F002.pdf")
    uploaded_file_id = Column(CHAR(36), ForeignKey("files.id"), nullable=True)  # Foreign key to files table
    page = Column(Integer, nullable=True)  # Page number in the PDF file
    extracted_type = Column(String(100), nullable=True)  # Type extracted from processing (e.g., "Architecture")
    uploaded_drawing_type = Column(SQLAlchemyEnum(DrawingTypeEnum), nullable=True)  # enum: design | structure | electrical | mechanical | other
    job_id = Column(CHAR(36), ForeignKey("jobs.id"), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Drawing(id={self.id}, name='{self.name}', uploaded_drawing_type={self.uploaded_drawing_type}, file={self.file}, page={self.page})>"
