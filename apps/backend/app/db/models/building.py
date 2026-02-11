import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base


class Building(Base):
    __tablename__ = "buildings"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return f"<Building(id={self.id}, name='{self.name}')>"
