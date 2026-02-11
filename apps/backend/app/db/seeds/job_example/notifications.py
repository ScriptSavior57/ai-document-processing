from app.db.models.notification import NotificationStatus, NotificationType

notifications = [
    {
        "id": "notif-example-g1-success",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "cccccccc-cccc-cccc-cccc-cccccccccccc",
        "type": NotificationType.CONVERSION_SUCCESS.value,
        "title": "Example Job Processing Complete",
        "message": "The conversion process completed successfully for Example Job. All data has been processed and is ready for use.",
        "status": NotificationStatus.READ.value,
        "batch_number": "batch_5",
        "error_details": None,
        "actual_url": "/jobs/11111111-1111-1111-1111-111111111111",
        "created_at": "2024-01-01 10:25:00",
        "updated_at": "2024-01-01 10:30:00",
        "read_at": "2024-01-01 10:30:00",
        "deleted_at": None,
    },
    {
        "id": "notif-example-g2-info",
        "job_id": "11111111-1111-1111-1111-111111111111",
        "generation_id": "dddddddd-dddd-dddd-dddd-dddddddddddd",
        "type": NotificationType.INFO.value,
        "title": "New Features Available for Example Job",
        "message": "We've added new features to help you manage your project more efficiently. Check out the updated dashboard for more details.",
        "status": NotificationStatus.UNREAD.value,
        "batch_number": None,
        "error_details": None,
        "actual_url": "/jobs/11111111-1111-1111-1111-111111111111",
        "created_at": "2024-01-02 10:00:00",
        "updated_at": "2024-01-02 10:00:00",
        "read_at": None,
        "deleted_at": None,
    },
]

