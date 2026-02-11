import logging
from abc import ABC, abstractmethod

from app.application.dtos.notification_dtos import (
    NotificationListResponseDto,
    NotificationMarkAsReadRequestDto,
    NotificationMarkAsReadResponseDto,
    NotificationResponseDto,
)
from app.db.models.notification import (
    NotificationStatus,
    NotificationType,
)
from app.domain.interfaces.notification_repository_interface import (
    NotificationRepositoryInterface,
)

logger = logging.getLogger(__name__)


class ApplicationNotificationServiceInterface(ABC):
    """Interface for application notification service."""

    @abstractmethod
    def get_notifications_for_user(
        self,
        user_id: str,
        user_role: str = None,
        page: int = 1,
        count_per_page: int = 20,
        status: str = None,
        notification_type: str = None
    ) -> NotificationListResponseDto:
        """Get notifications for a user with pagination.

        Args:
            user_id: User ID to get notifications for
            user_role: User role for job access validation
            page: Page number (1-based)
            count_per_page: Number of items per page
            status: Optional status filter
            notification_type: Optional type filter

        Returns:
            Paginated list of notifications with metadata
        """
        pass

    @abstractmethod
    def get_notification(self, notification_id: str, user_id: str, user_role: str = None) -> NotificationResponseDto:
        """Get a specific notification.

        Args:
            notification_id: ID of the notification
            user_id: User ID for security check
            user_role: User role for job access validation

        Returns:
            Notification data

        Raises:
            ValueError: If notification not found or doesn't belong to user
        """
        pass

    @abstractmethod
    def mark_notifications_as_read(
        self,
        user_id: str,
        request: NotificationMarkAsReadRequestDto,
        user_role: str = None
    ) -> NotificationMarkAsReadResponseDto:
        """Mark multiple notifications as read.

        Args:
            user_id: User ID for security check
            request: Request with notification IDs

        Returns:
            Response with update count
        """
        pass

    @abstractmethod
    def get_unread_count(self, user_id: str, user_role: str = None) -> int:
        """Get count of unread notifications for a user.

        Args:
            user_id: User ID
            user_role: User role for permission checking

        Returns:
            Count of unread notifications
        """
        pass

    @abstractmethod
    def update_notification(
        self,
        notification_id: str,
        user_id: str,
        status: str = None,
        user_role: str = None
    ) -> NotificationResponseDto:
        """Update a notification (e.g., mark as read).

        Args:
            notification_id: ID of the notification to update
            user_id: User ID for security check
            status: New status (e.g., 'READ')
            user_role: User role for job access validation

        Returns:
            Updated notification data

        Raises:
            ValueError: If notification not found or user doesn't have access
        """
        pass


class ApplicationNotificationServiceImpl(ApplicationNotificationServiceInterface):
    """Implementation of application notification service."""

    def __init__(self, notification_repository: NotificationRepositoryInterface):
        self._notification_repository = notification_repository

    def get_notifications_for_user(
        self,
        user_id: str,
        user_role: str = None,
        page: int = 1,
        count_per_page: int = 20,
        status: str = None,
        notification_type: str = None
    ) -> NotificationListResponseDto:
        """Get notifications for a user with pagination based on job access permissions."""
        try:
            logger.info(f"Getting notifications for user {user_id}, role: {user_role}, status: {status}, type: {notification_type}")

            # Parse filters
            status_enum = NotificationStatus(status) if status else None
            type_enum = NotificationType(notification_type) if notification_type else None

            # Get notifications from repository using permission-based method
            notifications, total_count = self._notification_repository.get_notifications_by_user_with_job_access(
                user_id=user_id,
                user_role=user_role,
                status=status_enum,
                notification_type=type_enum,
                page=page,
                count_per_page=count_per_page,
            )
            logger.info(f"Retrieved {len(notifications)} notifications, total: {total_count}")

            # Get unread count using the same permission logic
            unread_notifications, unread_total = self._notification_repository.get_notifications_by_user_with_job_access(
                user_id=user_id,
                user_role=user_role,
                status=NotificationStatus.UNREAD,
                notification_type=None,
                page=1,
                count_per_page=10000  # Get all unread for count
            )
            unread_count = unread_total

            # Convert to DTOs
            notification_dtos = []
            for i, notification in enumerate(notifications):
                logger.info(f"Processing notification {i}: type={type(notification)}, id={getattr(notification, 'id', 'NO_ID')}")
                try:
                    dto = NotificationResponseDto.model_validate(notification)
                    notification_dtos.append(dto)
                except Exception as dto_error:
                    logger.error(f"Failed to convert notification {i} to DTO: {dto_error}")
                    logger.error(f"Notification object: {notification}")
                    raise

            return NotificationListResponseDto(
                notifications=notification_dtos,
                total_count=total_count,
                unread_count=unread_count,
                page=page,
                count_per_page=count_per_page
            )
        except Exception as e:
            logger.error(f"Failed to get notifications for user {user_id}: {str(e)}")
            import traceback
            logger.error(f"Traceback: {traceback.format_exc()}")
            raise

    def get_notification(self, notification_id: str, user_id: str, user_role: str = None) -> NotificationResponseDto:
        """Get a specific notification with job access validation."""
        notification = self._notification_repository.get_notification(notification_id)

        if not notification:
            raise ValueError(f"Notification {notification_id} not found")

        # Check if user has access to this notification through job permissions
        from app.db.models.associations import JobUser
        from app.db.models.job import Job
        from app.db.session import get_db
        from app.shared.types.enums import UserRole

        db = next(get_db())

        # Get the job associated with this notification (directly from job_id)
        job = db.query(Job).filter(Job.id == notification.job_id).first()
        if not job:
            raise ValueError(f"Job {notification.job_id} not found")

        # Check job access based on user role
        if user_role == UserRole.ADMINISTRATOR.value or user_role == UserRole.MANAGER.value:
            # Administrators and Managers can see all notifications
            pass
        else:
            # Editors can only see notifications for jobs they have access to
            job_user = db.query(JobUser).filter(
                JobUser.job_id == job.id,
                JobUser.user_id == user_id
            ).first()

            if not job_user:
                raise ValueError(f"User {user_id} does not have access to job {job.id}")

        return NotificationResponseDto.model_validate(notification)

    def mark_notifications_as_read(
        self,
        user_id: str,
        request: NotificationMarkAsReadRequestDto,
        user_role: str = None
    ) -> NotificationMarkAsReadResponseDto:
        """Mark multiple notifications as read with permission checking."""
        # First, validate that the user has access to all the notifications
        accessible_notification_ids = []

        for notification_id in request.notification_ids:
            try:
                # Use get_notification which already has permission checking
                notification = self.get_notification(notification_id, user_id, user_role)
                if notification:
                    accessible_notification_ids.append(notification_id)
            except ValueError:
                # User doesn't have access to this notification, skip it
                logger.warning(f"User {user_id} attempted to mark notification {notification_id} as read without access")
                continue

        # Only mark notifications the user has access to
        updated_count = self._notification_repository.mark_notifications_as_read(
            notification_ids=accessible_notification_ids,
            user_id=user_id  # This parameter is kept for interface compatibility but not used in the query
            )
        logger.info(f"Marked {updated_count} notifications as read for user {user_id}")

        return NotificationMarkAsReadResponseDto(
            updated_count=updated_count,
            message=f"Marked {updated_count} notifications as read successfully"
        )

    def get_unread_count(self, user_id: str, user_role: str = None) -> int:
        """Get count of unread notifications for a user based on job access permissions."""
        if not user_role:
            # Fallback to old method if no role provided
            return self._notification_repository.get_unread_count_by_user(user_id)

        # Use permission-based method
        unread_notifications, unread_total = self._notification_repository.get_notifications_by_user_with_job_access(
            user_id=user_id,
            user_role=user_role,
            status=NotificationStatus.UNREAD,
            notification_type=None,
            page=1,
            count_per_page=10000  # Get all unread for count
            )
        return unread_total

    def update_notification(
        self,
        notification_id: str,
        user_id: str,
        status: str = None,
        user_role: str = None
    ) -> NotificationResponseDto:
        """Update a notification (e.g., mark as read) with job access validation."""
        # First, get the notification to verify access
        notification = self._notification_repository.get_notification(notification_id)

        if not notification:
            raise ValueError(f"Notification {notification_id} not found")

        # Check if user has access to this notification through job permissions
        from app.db.models.associations import JobUser
        from app.db.models.job import Job
        from app.db.session import get_db
        from app.shared.types.enums import UserRole

        db = next(get_db())

        # Get the job associated with this notification (directly from job_id)
        job = db.query(Job).filter(Job.id == notification.job_id).first()
        if not job:
            raise ValueError(f"Job {notification.job_id} not found")

        # Check job access based on user role
        if user_role == UserRole.ADMINISTRATOR.value or user_role == UserRole.MANAGER.value:
            # Administrators and Managers can update all notifications
            pass
        else:
            # Editors can only update notifications for jobs they have access to
            job_user = db.query(JobUser).filter(
                JobUser.job_id == job.id,
                JobUser.user_id == user_id
            ).first()

            if not job_user:
                raise ValueError(f"User {user_id} does not have access to job {job.id}")

        # Update the notification
        if status:
            status_enum = NotificationStatus(status)
            updated_notification = self._notification_repository.update_notification_status(
                notification_id, status_enum
            )
            if not updated_notification:
                raise ValueError(f"Failed to update notification {notification_id}")

            return NotificationResponseDto.model_validate(updated_notification)

        # If no status provided, just return the current notification
        return NotificationResponseDto.model_validate(notification)
