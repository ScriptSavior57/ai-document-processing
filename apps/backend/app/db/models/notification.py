import enum
import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, String, Text
from sqlalchemy import Enum as SQLEnum
from sqlalchemy.dialects.mysql import CHAR

from app.db.models._base import Base


class NotificationType(str, enum.Enum):
    """Type of notification."""
    CONVERSION_ERROR = "CONVERSION_ERROR"
    CONVERSION_SUCCESS = "CONVERSION_SUCCESS"
    SYSTEM_ERROR = "SYSTEM_ERROR"
    INFO = "INFO"


class NotificationStatus(str, enum.Enum):
    """Status of notification."""
    UNREAD = "UNREAD"
    READ = "READ"


class Notification(Base):
    """Notification model for user notifications."""
    __tablename__ = "notifications"

    id = Column(
        CHAR(36), primary_key=True, index=True, default=lambda: str(uuid.uuid4())
    )
    job_id = Column(CHAR(36), ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    generation_id = Column(CHAR(36), ForeignKey("generations.id", ondelete="CASCADE"), nullable=False)

    # Notification content
    type = Column(SQLEnum(NotificationType), nullable=False)
    title = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(SQLEnum(NotificationStatus), nullable=False, default=NotificationStatus.UNREAD)

    # Metadata
    batch_number = Column(String(10), nullable=True)  # e.g., "batch_1", "batch_2", etc.
    error_details = Column(Text, nullable=True)
    actual_url = Column(String(500), nullable=True)  # URL to navigate to when clicked

    # Timestamps
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)
    deleted_at = Column(DateTime, nullable=True)

    def __repr__(self):
        return (
            f"<Notification(id={self.id}, user_id={self.user_id}, "
            f"type={self.type}, title='{self.title}', status={self.status})>"
        )

    def mark_as_read(self) -> None:
        """Mark notification as read."""
        self.status = NotificationStatus.READ
        self.read_at = datetime.utcnow()

    def is_read(self) -> bool:
        """Check if notification is read."""
        return self.status == NotificationStatus.READ

    def is_unread(self) -> bool:
        """Check if notification is unread."""
        return self.status == NotificationStatus.UNREAD
