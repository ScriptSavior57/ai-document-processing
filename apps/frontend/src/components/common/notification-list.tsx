"use client";

import React, { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import { useTranslation } from "react-i18next";
import {
  Dropdown,
  DropdownTrigger,
  DropdownMenu,
  DropdownItem,
  Button,
  Badge,
  Spinner,
  Divider,
} from "@heroui/react";

import { NotificationService } from "@/lib/services/notification-service";
import {
  Notification,
  NotificationStatus,
  NotificationType,
} from "@/types/notification-types";

interface NotificationListProps {
  className?: string;
}

export const NotificationList: React.FC<NotificationListProps> = ({
  className = "",
}) => {
  const { t } = useTranslation(["notifications", "common"]);
  const router = useRouter();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [unreadCount, setUnreadCount] = useState(0);
  const [isLoading, setIsLoading] = useState(false);
  const [isOpen, setIsOpen] = useState(false);

  // Fetch notifications
  const fetchNotifications = useCallback(async () => {
    try {
      setIsLoading(true);
      const [notificationsResponse] = await Promise.all([
        NotificationService.getNotifications({
          page: 1,
          count_per_page: 10, // Show latest 10 notifications
        }),
        NotificationService.getUnreadCount(),
      ]);

      // Filter notifications to only show CONVERSION_SUCCESS and CONVERSION_ERROR
      const filteredNotifications = notificationsResponse.notifications.filter(
        (notification: Notification) =>
          notification.type === NotificationType.CONVERSION_SUCCESS ||
          notification.type === NotificationType.CONVERSION_ERROR,
      );

      // Calculate unread count from filtered notifications
      const filteredUnreadCount = filteredNotifications.filter(
        (notification: Notification) =>
          notification.status === NotificationStatus.UNREAD,
      ).length;

      setNotifications(filteredNotifications);
      setUnreadCount(filteredUnreadCount);
    } catch (error) {
      console.error("Failed to fetch notifications:", error);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Initial fetch
  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  // Polling for new notifications (every 15 minutes)
  useEffect(() => {
    const interval = setInterval(() => {
      if (!isOpen) {
        // Only poll when dropdown is closed to avoid disrupting user interaction
        fetchNotifications();
      }
    }, 900000);

    return () => clearInterval(interval);
  }, [fetchNotifications, isOpen]);

  // Handle notification click
  const handleNotificationClick = async (notification: Notification) => {
    try {
      // Mark as read if unread
      if (notification.status === NotificationStatus.UNREAD) {
        await NotificationService.markNotificationAsRead(notification.id);
        // Update local state
        setNotifications((prev: Notification[]) =>
          prev.map((n: Notification) =>
            n.id === notification.id
              ? {
                  ...n,
                  status: NotificationStatus.READ,
                  read_at: new Date().toISOString(),
                }
              : n,
          ),
        );
        setUnreadCount((prev: number) => Math.max(0, prev - 1));
      }

      // Navigate to job generation page if both job_id and generation_id exist
      if (notification.job_id && notification.generation_id) {
        router.push(
          `/jobs/${notification.job_id}/generations/${notification.generation_id}/v3`,
        );
      } else if (notification.actual_url) {
        router.push(notification.actual_url);
      }

      setIsOpen(false);
    } catch (error) {
      console.error("Failed to handle notification click:", error);
    }
  };

  // Mark all as read
  const handleMarkAllAsRead = async () => {
    try {
      const unreadIds = notifications
        .filter((n: Notification) => n.status === NotificationStatus.UNREAD)
        .map((n: Notification) => n.id);

      if (unreadIds.length > 0) {
        await NotificationService.markNotificationsAsRead(unreadIds);
        setNotifications((prev: Notification[]) =>
          prev.map((n: Notification) =>
            unreadIds.includes(n.id)
              ? {
                  ...n,
                  status: NotificationStatus.READ,
                  read_at: new Date().toISOString(),
                }
              : n,
          ),
        );
        setUnreadCount(0);
      }
    } catch (error) {
      console.error("Failed to mark all notifications as read:", error);
    }
  };

  // Get notification icon based on type
  const getNotificationIcon = (type: NotificationType) => {
    switch (type) {
      case NotificationType.CONVERSION_ERROR:
        return (
          <span
            className="material-icons text-danger"
            style={{ fontSize: "16px" }}
          >
            error
          </span>
        );
      case NotificationType.CONVERSION_SUCCESS:
        return (
          <span
            className="material-icons text-success"
            style={{ fontSize: "16px" }}
          >
            check_circle
          </span>
        );
      default:
        // This should not happen since we filter notifications
        return (
          <span
            className="material-icons text-primary"
            style={{ fontSize: "16px" }}
          >
            info
          </span>
        );
    }
  };

  // Get localized notification title based on type
  const getNotificationTitle = (notification: Notification): string => {
    switch (notification.type) {
      case NotificationType.CONVERSION_SUCCESS:
        return t("conversionSuccessTitle");
      case NotificationType.CONVERSION_ERROR:
        return t("conversionErrorTitle");
      default:
        // This should not happen since we filter notifications
        return notification.title;
    }
  };

  // Get localized notification message based on type
  const getNotificationMessage = (notification: Notification): string => {
    switch (notification.type) {
      case NotificationType.CONVERSION_SUCCESS:
        return t("conversionSuccessMessage");
      case NotificationType.CONVERSION_ERROR:
        return t("conversionErrorMessage");
      default:
        // This should not happen since we filter notifications
        return notification.message;
    }
  };

  // Format notification time
  const formatNotificationTime = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffInMinutes = Math.floor(
      (now.getTime() - date.getTime()) / (1000 * 60),
    );

    if (diffInMinutes < 1) return t("justNow", { ns: "common" });
    if (diffInMinutes < 60)
      return t("minutesAgo", { count: diffInMinutes, ns: "common" });

    const diffInHours = Math.floor(diffInMinutes / 60);

    if (diffInHours < 24)
      return t("hoursAgo", { count: diffInHours, ns: "common" });

    const diffInDays = Math.floor(diffInHours / 24);

    if (diffInDays < 7)
      return t("daysAgo", { count: diffInDays, ns: "common" });

    return date.toLocaleDateString();
  };

  return (
    <Dropdown
      className={className}
      isOpen={isOpen}
      placement="bottom-end"
      onOpenChange={setIsOpen}
    >
      <DropdownTrigger>
        <Button
          isIconOnly
          className="relative p-2"
          variant="light"
          onPress={() => setIsOpen(!isOpen)}
        >
          {unreadCount > 0 ? (
            <Badge
              className="min-w-[18px] min-h-[18px] text-[8px] font-bold flex items-center justify-center px-0.5 rounded-full"
              color="danger"
              content={unreadCount > 99 ? "99+" : unreadCount.toString()}
              placement="top-right"
              size="sm"
              style={{ transform: "translate(2px, -2px)" }}
            >
              <span
                className="material-icons text-primary"
                style={{ fontSize: "32px" }}
              >
                notifications
              </span>
            </Badge>
          ) : (
            <span className="material-icons" style={{ fontSize: "32px" }}>
              notifications_none
            </span>
          )}
        </Button>
      </DropdownTrigger>
      <DropdownMenu
        aria-label="Notifications"
        className="w-80 max-h-96 overflow-y-auto"
        closeOnSelect={false}
      >
        {[
          // Header
          <DropdownItem
            key="header"
            className="h-14 gap-2"
            textValue="Notifications Header"
          >
            <div className="flex justify-between items-center w-full">
              <span className="font-semibold text-lg">{t("title")}</span>
              {unreadCount > 0 && (
                <Button
                  color="primary"
                  size="sm"
                  variant="light"
                  onPress={handleMarkAllAsRead}
                >
                  {t("markAllRead")}
                </Button>
              )}
            </div>
          </DropdownItem>,

          // Divider
          <DropdownItem key="divider" className="p-0" textValue="divider">
            <Divider />
          </DropdownItem>,

          // Loading state
          ...(isLoading
            ? [
                <DropdownItem key="loading" textValue="Loading">
                  <div className="flex justify-center items-center py-4">
                    <Spinner size="sm" />
                  </div>
                </DropdownItem>,
              ]
            : []),

          // Empty state
          ...(!isLoading && notifications.length === 0
            ? [
                <DropdownItem key="empty" textValue="No notifications">
                  <div className="text-center py-4 text-gray-500">
                    {t("noNotifications")}
                  </div>
                </DropdownItem>,
              ]
            : []),

          // Notifications
          ...(!isLoading && notifications.length > 0
            ? notifications.map((notification: Notification) => (
                <DropdownItem
                  key={notification.id}
                  className={`h-auto py-3 ${
                    notification.status === NotificationStatus.UNREAD
                      ? "bg-primary-50"
                      : ""
                  }`}
                  textValue={notification.title}
                  onPress={() => handleNotificationClick(notification)}
                >
                  <div className="flex gap-3 w-full">
                    <div className="flex-shrink-0 mt-1">
                      {getNotificationIcon(notification.type)}
                    </div>
                    <div className="flex-1 min-w-0">
                      <div className="flex justify-between items-start gap-2">
                        <h4
                          className={`text-sm font-medium truncate ${
                            notification.status === NotificationStatus.UNREAD
                              ? "text-foreground"
                              : "text-foreground-600"
                          }`}
                        >
                          {getNotificationTitle(notification)}
                        </h4>
                        <span className="text-xs text-foreground-400 flex-shrink-0">
                          {formatNotificationTime(notification.created_at)}
                        </span>
                      </div>
                      <p className="text-xs text-foreground-600 mt-1 line-clamp-2">
                        {getNotificationMessage(notification)}
                      </p>
                      {notification.status === NotificationStatus.UNREAD && (
                        <div className="w-2 h-2 bg-primary rounded-full mt-2" />
                      )}
                    </div>
                  </div>
                </DropdownItem>
              ))
            : []),
        ]}
      </DropdownMenu>
    </Dropdown>
  );
};
