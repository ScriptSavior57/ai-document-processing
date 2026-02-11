import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import DrawingTypeEnum


class Room(Base):
    __tablename__ = "rooms"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)
    uploaded_drawing_type = Column(SQLAlchemyEnum(DrawingTypeEnum), nullable=True)  # enum: design | structure | electrical | mechanical | other

    # Foreign keys
    file_id = Column(CHAR(36), ForeignKey("files.id"), nullable=True)
    job_id = Column(CHAR(36), ForeignKey("jobs.id"), nullable=True)
    generation_id = Column(CHAR(36), ForeignKey("generations.id"), nullable=True)
    floor_id = Column(CHAR(36), ForeignKey("floors.id"), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    # file = relationship("File", back_populates="rooms")
    # job = relationship("Job", back_populates="rooms")
    # generation = relationship("Generation", back_populates="rooms")
    # floor = relationship("Floor", back_populates="rooms")
    # elements = relationship("Element", back_populates="room")
    # drawings = relationship("Drawing", back_populates="room")

    def __repr__(self):
        return f"<Room(id={self.id}, name='{self.name}')>"
