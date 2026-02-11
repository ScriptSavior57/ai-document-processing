from abc import ABC, abstractmethod
from typing import List, Optional, Tuple

from app.db.models.notification import (
    Notification,
    NotificationStatus,
    NotificationType,
)


class NotificationRepositoryInterface(ABC):
    """Interface for notification repository operations."""

    @abstractmethod
    def get_notification(self, notification_id: str) -> Optional[Notification]:
        """Get notification by ID.

        Args:
            notification_id: ID of the notification

        Returns:
            Notification if found, None otherwise
        """
        pass

    @abstractmethod
    def get_notifications_by_user(
        self,
        user_id: str,
        status: Optional[NotificationStatus] = None,
        notification_type: Optional[NotificationType] = None,
        page: int = 1,
        count_per_page: int = 20
    ) -> Tuple[List[Notification], int]:
        """Get notifications for a user with pagination.

        Args:
            user_id: User ID to get notifications for
            status: Optional status filter
            notification_type: Optional type filter
            page: Page number (1-based)
            count_per_page: Number of items per page

        Returns:
            Tuple of (notifications list, total count)
        """
        pass

    @abstractmethod
    def get_unread_count_by_user(self, user_id: str) -> int:
        """Get count of unread notifications for a user.

        Args:
            user_id: User ID

        Returns:
            Count of unread notifications
        """
        pass

    @abstractmethod
    def mark_notifications_as_read(self, notification_ids: List[str], user_id: str) -> int:
        """Mark multiple notifications as read.

        Args:
            notification_ids: List of notification IDs to mark as read
            user_id: User ID (for security check)

        Returns:
            Number of notifications updated
        """
        pass

    @abstractmethod
    def get_notifications_by_generation(self, generation_id: str) -> List[Notification]:
        """Get all notifications for a specific generation.

        Args:
            generation_id: Generation ID

        Returns:
            List of notifications for the generation
        """
        pass

    @abstractmethod
    def get_notifications_by_user_with_job_access(
        self,
        user_id: str,
        user_role: str,
        status: Optional[NotificationStatus] = None,
        notification_type: Optional[NotificationType] = None,
        page: int = 1,
        count_per_page: int = 20
    ) -> Tuple[List[Notification], int]:
        """Get notifications for a user based on job access permissions.

        Args:
            user_id: User ID to get notifications for
            user_role: User role for permission checking
            status: Optional status filter
            notification_type: Optional type filter
            page: Page number (1-based)
            count_per_page: Number of items per page

        Returns:
            Tuple of (notifications list, total count)
        """
        pass

    @abstractmethod
    def update_notification_status(
        self,
        notification_id: str,
        status: NotificationStatus
    ) -> Optional[Notification]:
        """Update notification status.

        Args:
            notification_id: ID of the notification to update
            status: New status to set

        Returns:
            Updated notification if found, None otherwise
        """
        pass

