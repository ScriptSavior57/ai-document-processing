import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import DrawingTypeEnum


class Equipment(Base):
    __tablename__ = "equipments"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)
    code = Column(String(100), nullable=True)
    extracted_type = Column(String(100), nullable=True)
    uploaded_drawing_type = Column(SQLAlchemyEnum(DrawingTypeEnum), nullable=True)  # enum: design | structure | electrical | mechanical | other
    # not use
    status = Column(SQLAlchemyEnum("Available", "In Use", name="elementstatus"), nullable=True, default="Available")

    # Foreign keys
    file_id = Column(CHAR(36), ForeignKey("files.id"), nullable=True)
    job_id = Column(CHAR(36), ForeignKey("jobs.id"), nullable=True)
    generation_id = Column(CHAR(36), ForeignKey("generations.id"), nullable=True)
    table_figure_id = Column(CHAR(36), ForeignKey("table_figures.id"), nullable=True)
    room_id = Column(CHAR(36), ForeignKey("rooms.id"), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Equipment(id={self.id}, name='{self.name}', status='{self.status}', code='{self.code}')>"
