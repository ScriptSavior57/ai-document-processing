from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy import and_, desc
from sqlalchemy.orm import Session

from app.db.models.notification import (
    Notification,
    NotificationStatus,
    NotificationType,
)
from app.domain.interfaces.notification_repository_interface import (
    NotificationRepositoryInterface,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class NotificationRepositoryImpl(NotificationRepositoryInterface, BaseMySqlRepository):
    """Implementation of notification repository using SQLAlchemy."""

    def __init__(self, session: Session):
        super().__init__(session)
        self._session = session

    def get_notification(self, notification_id: str) -> Optional[Notification]:
        """Get notification by ID."""
        return (
            self._session.query(Notification)
            .filter(
                and_(
                    Notification.id == notification_id,
                    Notification.deleted_at.is_(None)
                )
            )
            .first()
        )

    def get_notifications_by_user(
        self,
        user_id: str,
        status: Optional[NotificationStatus] = None,
        notification_type: Optional[NotificationType] = None,
        page: int = 1,
        count_per_page: int = 20
    ) -> Tuple[List[Notification], int]:
        """Get notifications for a user with pagination.

        Note: This method is deprecated. Use get_notifications_by_user_with_job_access instead.
        """
        # Since user_id column was removed, return empty results
        # This method should not be used anymore
        return [], 0

    def get_unread_count_by_user(self, user_id: str) -> int:
        """Get count of unread notifications for a user.

        Note: This method is deprecated. Use get_notifications_by_user_with_job_access instead.
        """
        # Since user_id column was removed, return 0
        # This method should not be used anymore
        return 0

    def mark_notifications_as_read(self, notification_ids: List[str], user_id: str) -> int:
        """Mark multiple notifications as read."""
        if not notification_ids:
            return 0

        # Simply update the notifications by ID without user_id check
        # The permission check should be done at the service layer
        updated_count = (
            self._session.query(Notification)
            .filter(
                and_(
                    Notification.id.in_(notification_ids),
                    Notification.status == NotificationStatus.UNREAD,
                    Notification.deleted_at.is_(None)
                )
            )
            .update(
                {
                    "status": NotificationStatus.READ,
                    "read_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow()
                },
                synchronize_session=False
            )
        )

        self._session.commit()
        return updated_count

    def get_notifications_by_generation(self, generation_id: str) -> List[Notification]:
        """Get all notifications for a specific generation."""
        return (
            self._session.query(Notification)
            .filter(
                and_(
                    Notification.generation_id == generation_id,
                    Notification.deleted_at.is_(None)
                )
            )
            .all()
        )

    def get_notifications_by_user_with_job_access(
        self,
        user_id: str,
        user_role: str,
        status: Optional[NotificationStatus] = None,
        notification_type: Optional[NotificationType] = None,
        page: int = 1,
        count_per_page: int = 20
    ) -> Tuple[List[Notification], int]:
        """Get notifications based on user role permissions."""
        import logging

        from app.db.models.associations import JobUser
        from app.db.models.job import Job
        from app.shared.types.enums import UserRole

        logger = logging.getLogger(__name__)
        logger.info(f"🔍 Getting notifications for user_role={user_role}, status={status}, type={notification_type}")

        # First, let's check if there are any notifications at all
        total_notifications = self._session.query(Notification).filter(
            Notification.deleted_at.is_(None)
        ).count()
        logger.info(f"📊 Total notifications in database: {total_notifications}")

        # Check if there are any jobs
        total_jobs = self._session.query(Job).filter(Job.deleted_at.is_(None)).count()
        logger.info(f"📊 Total jobs in database: {total_jobs}")

        # Check notifications with job_id
        notifications_with_job = self._session.query(Notification).filter(
            and_(
                Notification.deleted_at.is_(None),
                Notification.job_id.isnot(None)
            )
        ).count()
        logger.info(f"📊 Notifications with job_id: {notifications_with_job}")

        # Base query - get all notifications with valid jobs
        query = (
            self._session.query(Notification)
            .join(Job, Notification.job_id == Job.id)
            .filter(
                and_(
                    Notification.deleted_at.is_(None),
                    Job.deleted_at.is_(None)
                )
            )
        )

        # Check count after join
        join_count = query.count()
        logger.info(f"📊 Notifications after joining with jobs: {join_count}")

        # Apply role-based filtering
        if user_role == UserRole.ADMINISTRATOR.value:
            # Administrators should NOT have access to notifications
            logger.info("🚫 User is ADMINISTRATOR - no access to notifications")
            return [], 0
        elif user_role == UserRole.MANAGER.value:
            # Managers (PJC on client side) can only see notifications for jobs they have access to
            logger.info("👔 User is MANAGER - filtering by job access (PJC level)")

            if user_id:
                # Check user's job access
                user_job_count = self._session.query(JobUser).filter(JobUser.user_id == user_id).count()
                logger.info(f"📊 Manager has access to {user_job_count} jobs")

                query = query.join(JobUser, Job.id == JobUser.job_id).filter(
                    JobUser.user_id == user_id
                )

                after_permission_count = query.count()
                logger.info(f"📊 Notifications after MANAGER permission filtering: {after_permission_count}")
            else:
                logger.warning("⚠️ MANAGER user without user_id - cannot filter by job access")
                # Return empty result for MANAGER without user_id
                return [], 0
        elif user_role == UserRole.EDITOR.value:
            # Editors (job-specific PJC or staff) can only see notifications for jobs they have access to
            logger.info("✏️ User is EDITOR - filtering by job access (job-specific level)")

            if user_id:
                # Check user's job access
                user_job_count = self._session.query(JobUser).filter(JobUser.user_id == user_id).count()
                logger.info(f"📊 Editor has access to {user_job_count} jobs")

                query = query.join(JobUser, Job.id == JobUser.job_id).filter(
                    JobUser.user_id == user_id
                )

                after_permission_count = query.count()
                logger.info(f"📊 Notifications after EDITOR permission filtering: {after_permission_count}")
            else:
                logger.warning("⚠️ EDITOR user without user_id - cannot filter by job access")
                # Return empty result for EDITOR without user_id
                return [], 0
        else:
            # Unknown role - return empty result for security
            logger.warning(f"⚠️ Unknown user role: {user_role} - returning empty result")
            return [], 0

        # Apply filters
        if status:
            query = query.filter(Notification.status == status)
            logger.info(f"🔍 Applied status filter: {status}")

        if notification_type:
            query = query.filter(Notification.type == notification_type)
            logger.info(f"🔍 Applied type filter: {notification_type}")

        # Get total count before pagination
        total_count = query.count()
        logger.info(f"📊 Final count after all filters: {total_count}")

        # Apply pagination and ordering
        notifications = (
            query
            .order_by(desc(Notification.created_at))
            .offset((page - 1) * count_per_page)
            .limit(count_per_page)
            .all()
        )

        logger.info(f"📋 Returning {len(notifications)} notifications (page {page}, per_page {count_per_page})")
        return notifications, total_count

    def update_notification_status(
        self,
        notification_id: str,
        status: NotificationStatus
    ) -> Optional[Notification]:
        """Update notification status."""
        notification = self._session.query(Notification).filter(
            and_(
                Notification.id == notification_id,
                Notification.deleted_at.is_(None)
            )
        ).first()

        if not notification:
            return None

        # Update status and read_at timestamp if marking as read
        notification.status = status
        notification.updated_at = datetime.utcnow()

        if status == NotificationStatus.READ:
            notification.read_at = datetime.utcnow()

        self._session.commit()
        self._session.refresh(notification)

        return notification
