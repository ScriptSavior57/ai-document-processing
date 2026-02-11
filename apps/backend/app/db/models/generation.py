import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base


class BatchStatus(str, enum.Enum):
    """Status of a generation batch."""
    NOT_TRIGGERED = "NOT_TRIGGERED"
    TRIGGERED = "TRIGGERED"
    SUCCESS = "SUCCESS"
    FAIL = "FAIL"


class Generation(Base):
    """Generation model for tracking job generation batches."""
    __tablename__ = "generations"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    job_id = Column(CHAR(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    launched_at = Column(DateTime, nullable=True)

    # Batch 1
    batch_1_status = Column(SQLEnum(BatchStatus), nullable=False, default=BatchStatus.NOT_TRIGGERED)
    batch_1_updated_at = Column(DateTime, nullable=True)

    # Batch 2
    batch_2_status = Column(SQLEnum(BatchStatus), nullable=False, default=BatchStatus.NOT_TRIGGERED)
    batch_2_updated_at = Column(DateTime, nullable=True)

    # Batch 3
    batch_3_status = Column(SQLEnum(BatchStatus), nullable=False, default=BatchStatus.NOT_TRIGGERED)
    batch_3_updated_at = Column(DateTime, nullable=True)

    # Batch 4
    batch_4_status = Column(SQLEnum(BatchStatus), nullable=False, default=BatchStatus.NOT_TRIGGERED)
    batch_4_updated_at = Column(DateTime, nullable=True)

    # Batch 5
    batch_5_status = Column(SQLEnum(BatchStatus), nullable=False, default=BatchStatus.NOT_TRIGGERED)
    batch_5_updated_at = Column(DateTime, nullable=True)

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return (
            f"<Generation(id={self.id}, job_id={self.job_id}, "
            f"batch_1_status={self.batch_1_status}, batch_2_status={self.batch_2_status}, "
            f"batch_3_status={self.batch_3_status}, batch_4_status={self.batch_4_status}, "
            f"batch_5_status={self.batch_5_status})>"
        )

    @property
    def is_complete(self) -> bool:
        """Check if all batches are in a final state (success or fail)."""
        return all(
            status in (BatchStatus.SUCCESS, BatchStatus.FAIL)
            for status in (
                self.batch_1_status,
                self.batch_2_status,
                self.batch_3_status,
                self.batch_4_status,
                self.batch_5_status,
            )
        )

    @property
    def has_failed(self) -> bool:
        """Check if any batch has failed."""
        return any(
            status == BatchStatus.FAIL
            for status in (
                self.batch_1_status,
                self.batch_2_status,
                self.batch_3_status,
                self.batch_4_status,
                self.batch_5_status,
            )
        )

    @property
    def is_successful(self) -> bool:
        """Check if all batches have succeeded."""
        return all(
            status == BatchStatus.SUCCESS
            for status in (
                self.batch_1_status,
                self.batch_2_status,
                self.batch_3_status,
                self.batch_4_status,
                self.batch_5_status,
            )
        )

    def get_batch_status(self, batch_number: int) -> tuple[BatchStatus, datetime | None]:
        """
        Get the status and update time for a specific batch.

        Args:
            batch_number: Number of the batch (1-5)

        Returns:
            Tuple of (status, updated_at)

        Raises:
            ValueError: If batch number is not between 1 and 5
        """
        if not 1 <= batch_number <= 5:
            raise ValueError("Batch number must be between 1 and 5")

        status = getattr(self, f"batch_{batch_number}_status")
        updated_at = getattr(self, f"batch_{batch_number}_updated_at")
        return status, updated_at

    def update_batch_status(self, batch_number: int, status: BatchStatus) -> None:
        """
        Update the status of a specific batch.

        Args:
            batch_number: Number of the batch (1-5)
            status: New status for the batch

        Raises:
            ValueError: If batch number is not between 1 and 5
        """
        if not 1 <= batch_number <= 5:
            raise ValueError("Batch number must be between 1 and 5")

        setattr(self, f"batch_{batch_number}_status", status)
        setattr(self, f"batch_{batch_number}_updated_at", datetime.utcnow())
        self.updated_at = datetime.utcnow()
