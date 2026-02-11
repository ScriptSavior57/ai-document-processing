import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base


class File(Base):
    __tablename__ = "files"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    file_name = Column(String(255), nullable=False)
    file_path = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=True)
    type = Column(String(100), nullable=True)
    building_id = Column(CHAR(36), ForeignKey("buildings.id"), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    building = relationship("Building", foreign_keys=[building_id])
    # drawings = relationship("Drawing", back_populates="file")
    # figures = relationship("Figure", back_populates="file")
    # elements = relationship("Element", back_populates="file")
    # rooms = relationship("Room", back_populates="file")
    # floors = relationship("Floor", back_populates="file")
    # drawings = relationship("Drawing", back_populates="file")

    def __repr__(self):
        return f"<File(id={self.id}, file_name='{self.file_name}')>"
