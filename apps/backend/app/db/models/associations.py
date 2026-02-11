import uuid

from sqlalchemy import Column, ForeignKey, UniqueConstraint
from sqlalchemy import Enum as SQLAlchemyEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base
from app.shared.types.enums import JobUserType


class JobUser(Base):
    __tablename__ = "job_user_relation"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    job_id = Column(CHAR(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    type = Column(SQLAlchemyEnum(JobUserType), nullable=False, default=JobUserType.STAFF)

    __table_args__ = (
        UniqueConstraint('job_id', 'user_id', name='uq_job_user'),
    )

JobUserRelation = JobUser.__table__

class BuildingJob(Base):
    __tablename__ = "building_job_relation"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    building_id = Column(CHAR(36), ForeignKey("buildings.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(CHAR(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)

    __table_args__ = (
        UniqueConstraint('building_id', 'job_id', name='uq_building_job'),
    )

BuildingJobRelation = BuildingJob.__table__
