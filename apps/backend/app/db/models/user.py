import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base
from app.db.models.associations import JobUserRelation
from app.shared.types.enums import UserRole


class User(Base):
    __tablename__ = "users"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    first_name = Column(String(255), nullable=False)
    last_name = Column(String(255), nullable=False)
    email_address = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)

    role = Column(SQLAlchemyEnum(UserRole), nullable=False, default=UserRole.EDITOR)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    jobs = relationship("Job", secondary=JobUserRelation, back_populates="users")

    def __repr__(self):
        return f"<User(id={self.id}, first_name='{self.first_name}', last_name='{self.last_name}', email_address='{self.email_address}', role={self.role})>"
