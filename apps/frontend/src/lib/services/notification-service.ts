import api from "./_api";

import {
  Notification,
  NotificationListResponse,
  NotificationUpdateRequest,
  NotificationMarkAsReadResponse,
  UnreadCountResponse,
  NotificationStatus,
  NotificationType,
} from "@/types/notification-types";

export class NotificationService {
  /**
   * Get notifications for the current user with pagination and filtering
   */
  static async getNotifications(params?: {
    page?: number;
    count_per_page?: number;
    status?: NotificationStatus;
    notification_type?: NotificationType;
  }): Promise<NotificationListResponse> {
    const searchParams = new URLSearchParams();

    if (params?.page) searchParams.append("page", params.page.toString());
    if (params?.count_per_page)
      searchParams.append("count_per_page", params.count_per_page.toString());
    if (params?.status) searchParams.append("status", params.status);
    if (params?.notification_type)
      searchParams.append("notification_type", params.notification_type);

    const response = await api.get(
      `/notifications/?${searchParams.toString()}`,
    );

    return response.data;
  }

  /**
   * Get unread notification count
   */
  static async getUnreadCount(): Promise<UnreadCountResponse> {
    const response = await api.get("/notifications/unread-count");

    return response.data;
  }

  /**
   * Get a specific notification by ID
   */
  static async getNotification(notificationId: string): Promise<Notification> {
    const response = await api.get(`/notifications/${notificationId}`);

    return response.data;
  }

  /**
   * Update a notification (e.g., mark as read)
   */
  static async updateNotification(
    notificationId: string,
    updateData: NotificationUpdateRequest,
  ): Promise<Notification> {
    const searchParams = new URLSearchParams();

    if (updateData.status) {
      searchParams.append("status", updateData.status);
    }

    const response = await api.put(
      `/notifications/${notificationId}?${searchParams.toString()}`,
    );

    return response.data;
  }

  /**
   * Mark multiple notifications as read
   */
  static async markNotificationsAsRead(
    notificationIds: string[],
  ): Promise<NotificationMarkAsReadResponse> {
    const response = await api.post("/notifications/mark-as-read", {
      notification_ids: notificationIds,
    });

    return response.data;
  }

  /**
   * Mark a single notification as read
   */
  static async markNotificationAsRead(
    notificationId: string,
  ): Promise<Notification> {
    return this.updateNotification(notificationId, {
      status: NotificationStatus.READ,
    });
  }

  /**
   * Get only unread notifications
   */
  static async getUnreadNotifications(params?: {
    page?: number;
    count_per_page?: number;
  }): Promise<NotificationListResponse> {
    return this.getNotifications({
      ...params,
      status: NotificationStatus.UNREAD,
    });
  }

  /**
   * Get only conversion error notifications
   */
  static async getConversionErrorNotifications(params?: {
    page?: number;
    count_per_page?: number;
  }): Promise<NotificationListResponse> {
    return this.getNotifications({
      ...params,
      notification_type: NotificationType.CONVERSION_ERROR,
    });
  }
}
