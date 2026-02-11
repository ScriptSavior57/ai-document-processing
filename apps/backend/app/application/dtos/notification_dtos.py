from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel

from app.db.models.notification import NotificationStatus, NotificationType


# Request DTOs
class NotificationMarkAsReadRequestDto(BaseModel):
    notification_ids: List[str]


# Response DTOs
class NotificationResponseDto(BaseModel):
    id: str
    job_id: str
    generation_id: str
    type: NotificationType
    title: str
    message: str
    status: NotificationStatus
    batch_number: Optional[str] = None
    error_details: Optional[str] = None
    actual_url: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    read_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NotificationListResponseDto(BaseModel):
    notifications: List[NotificationResponseDto]
    total_count: int
    unread_count: int
    page: int
    count_per_page: int


class NotificationMarkAsReadResponseDto(BaseModel):
    updated_count: int
    message: str = "Notifications marked as read successfully"


