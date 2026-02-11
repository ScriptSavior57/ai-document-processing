import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, String
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from app.db.models._base import Base
from app.db.models.associations import JobUserRelation
from app.shared.types.enums import JobStatus


class Job(Base):
    __tablename__ = "jobs"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    name = Column(String(255), nullable=False)
    jvm_client_code = Column(String(100), nullable=False)
    client_name = Column(String(100), nullable=False)
    job_code = Column(String(100), nullable=False, unique=True, index=True)
    summary = Column(String(255), nullable=True)
    description = Column(String(255), nullable=True)
    status = Column(SQLAlchemyEnum(JobStatus), default=JobStatus.NEW)
    year_built = Column(String(255), nullable=True)

    created_at = Column(DateTime, nullable=False, default=datetime.now)
    updated_at = Column(
        DateTime, nullable=False, default=datetime.now, onupdate=datetime.now
    )
    deleted_at = Column(DateTime, nullable=True)

    # Relationships
    users = relationship("User", secondary=JobUserRelation, back_populates="jobs")
    generations = relationship(
        "Generation",
        backref="job",
        lazy="selectin",  # Default to selectin loading
        cascade="all, delete-orphan"
    )

    def __repr__(self):
        return f"<Job(id={self.id}, name='{self.name}', status={self.status})>"
