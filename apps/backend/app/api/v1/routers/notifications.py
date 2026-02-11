from typing import Optional

from fastapi import APIRouter, Depends, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.api.v1.middlewares.auth_middleware import require_roles
from app.application.dtos.base_response import ErrorResponseDto, MessageDto
from app.application.dtos.notification_dtos import (
    NotificationListResponseDto,
    NotificationMarkAsReadRequestDto,
    NotificationMarkAsReadResponseDto,
    NotificationResponseDto,
)
from app.application.services.notification_service_impl import (
    ApplicationNotificationServiceInterface,
)
from app.db.models.user import UserRole
from app.db.session import get_db

router = APIRouter(tags=["notifications"])


# Remove the custom check_authentication function - we'll use the same pattern as other routers


def getNotificationService(db: Session = Depends(get_db)) -> ApplicationNotificationServiceInterface:
    """Dependency to get notification service instance."""
    from app.application.services.notification_service_impl import (
        ApplicationNotificationServiceImpl,
    )
    from app.infrastructure.repositories.notification_repository_impl import (
        NotificationRepositoryImpl,
    )

    notification_repository = NotificationRepositoryImpl(db)
    return ApplicationNotificationServiceImpl(notification_repository)


@router.get(
    "/",
    response_model=NotificationListResponseDto,
    summary="Get user notifications",
    description="Get paginated list of notifications for the current user",
    responses={
        200: {"description": "Notifications retrieved successfully"},
        401: {"description": "Authentication required"},
        500: {"description": "Internal server error"}
    }
)
async def get_notifications(
    page: int = Query(1, ge=1, description="Page number (1-based)"),
    count_per_page: int = Query(20, ge=1, le=100, description="Number of items per page"),
    notification_status: Optional[str] = Query(None, alias="status", description="Filter by status (UNREAD, read)"),
    notification_type: Optional[str] = Query(None, description="Filter by type (CONVERSION_ERROR, etc.)"),
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER, UserRole.ADMINISTRATOR)),
    notification_service: ApplicationNotificationServiceInterface = Depends(getNotificationService)
):
    """Get notifications for the current user."""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:

        return notification_service.get_notifications_for_user(
            user_id=user.id,
            user_role=user.role.value,
            page=page,
            count_per_page=count_per_page,
            status=notification_status,
            notification_type=notification_type
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="NOTIFICATION_ERROR",
                messages=[MessageDto(message=f"Failed to get notifications: {str(e)}")]
            ).dict()
        )


@router.get(
    "/unread-count",
    response_model=dict,
    summary="Get unread notification count",
    description="Get count of unread notifications for the current user",
    responses={
        200: {"description": "Unread count retrieved successfully"},
        401: {"description": "Authentication required"},
        500: {"description": "Internal server error"}
    }
)
async def get_unread_count(
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER, UserRole.ADMINISTRATOR)),
    notification_service: ApplicationNotificationServiceInterface = Depends(getNotificationService)
):
    """Get unread notification count for the current user."""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:

        unread_count = notification_service.get_unread_count(user.id, user.role.value)
        return {"unread_count": unread_count}
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="NOTIFICATION_ERROR",
                messages=[MessageDto(message=f"Failed to get unread count: {str(e)}")]
            ).dict()
        )


@router.get(
    "/{notification_id}",
    response_model=NotificationResponseDto,
    summary="Get specific notification",
    description="Get details of a specific notification",
    responses={
        200: {"description": "Notification retrieved successfully"},
        401: {"description": "Authentication required"},
        404: {"description": "Notification not found"},
        500: {"description": "Internal server error"}
    }
)
async def get_notification(
    notification_id: str,
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER, UserRole.ADMINISTRATOR)),
    notification_service: ApplicationNotificationServiceInterface = Depends(getNotificationService)
):
    """Get a specific notification."""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        return notification_service.get_notification(notification_id, user.id, user.role.value)
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="NOTIFICATION_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict()
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="NOTIFICATION_ERROR",
                messages=[MessageDto(message=f"Failed to get notification: {str(e)}")]
            ).dict()
        )


@router.put(
    "/{notification_id}",
    response_model=NotificationResponseDto,
    summary="Update notification",
    description="Update a specific notification (e.g., mark as read)",
    responses={
        200: {"description": "Notification updated successfully"},
        401: {"description": "Authentication required"},
        404: {"description": "Notification not found"},
        500: {"description": "Internal server error"}
    }
)
async def update_notification(
    notification_id: str,
    status: Optional[str] = Query(None, description="New status (READ, UNREAD)"),
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER, UserRole.ADMINISTRATOR)),
    notification_service: ApplicationNotificationServiceInterface = Depends(getNotificationService)
):
    """Update a specific notification."""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        return notification_service.update_notification(
            notification_id=notification_id,
            user_id=user.id,
            status=status,
            user_role=user.role.value
        )
    except ValueError as e:
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content=ErrorResponseDto(
                code="NOTIFICATION_NOT_FOUND",
                messages=[MessageDto(message=str(e))]
            ).dict()
        )
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="NOTIFICATION_ERROR",
                messages=[MessageDto(message=f"Failed to update notification: {str(e)}")]
            ).dict()
        )


@router.post(
    "/mark-as-read",
    response_model=NotificationMarkAsReadResponseDto,
    summary="Mark notifications as read",
    description="Mark multiple notifications as read",
    responses={
        200: {"description": "Notifications marked as read successfully"},
        401: {"description": "Authentication required"},
        500: {"description": "Internal server error"}
    }
)
async def mark_notifications_as_read(
    request: NotificationMarkAsReadRequestDto,
    user=Depends(require_roles(UserRole.EDITOR, UserRole.MANAGER, UserRole.ADMINISTRATOR)),
    notification_service: ApplicationNotificationServiceInterface = Depends(getNotificationService)
):
    """Mark multiple notifications as read."""
    # Check authentication
    if isinstance(user, JSONResponse):
        return user

    try:
        return notification_service.mark_notifications_as_read(user.id, request, user.role.value)
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=ErrorResponseDto(
                code="NOTIFICATION_ERROR",
                messages=[MessageDto(message=f"Failed to mark notifications as read: {str(e)}")]
            ).dict()
        )


