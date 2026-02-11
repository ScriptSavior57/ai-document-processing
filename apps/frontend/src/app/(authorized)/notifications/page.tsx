"use client";

import React, { useState, useEffect } from "react";
import { useTranslation } from "react-i18next";
import { useRouter } from "next/navigation";
import {
  Card,
  CardBody,
  Button,
  Spinner,
  Pagination,
  Select,
  SelectItem,
} from "@heroui/react";

import { NotificationService } from "@/lib/services/notification-service";
import {
  Notification,
  NotificationStatus,
  NotificationType,
} from "@/types/notification-types";

export default function NotificationsPage() {
  const { t } = useTranslation(["notifications", "common"]);
  const router = useRouter();
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);
  const [totalCount, setTotalCount] = useState(0);
  const [currentPage, setCurrentPage] = useState(1);
  const [statusFilter, setStatusFilter] = useState<NotificationStatus | "">("");
  const [typeFilter, setTypeFilter] = useState<NotificationType | "">("");
  const itemsPerPage = 20;

  const fetchNotifications = async () => {
    try {
      setLoading(true);
      const response = await NotificationService.getNotifications({
        page: currentPage,
        count_per_page: itemsPerPage,
        status: statusFilter || undefined,
        notification_type: typeFilter || undefined,
      });

      // Filter notifications to only show CONVERSION_SUCCESS and CONVERSION_ERROR
      const filteredNotifications = response.notifications.filter(
        (notification: Notification) =>
          notification.type === NotificationType.CONVERSION_SUCCESS ||
          notification.type === NotificationType.CONVERSION_ERROR,
      );

      setNotifications(filteredNotifications);
      setTotalCount(filteredNotifications.length);
    } catch (error) {
      console.error("Failed to fetch notifications:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchNotifications();
  }, [currentPage, statusFilter, typeFilter]);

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
      }

      // Navigate to job generation page if both job_id and generation_id exist
      if (notification.job_id && notification.generation_id) {
        router.push(
          `/jobs/${notification.job_id}/generations/${notification.generation_id}`,
        );
      } else if (notification.actual_url) {
        router.push(notification.actual_url);
      }
    } catch (error) {
      console.error("Failed to handle notification click:", error);
    }
  };

  const getNotificationIcon = (type: NotificationType) => {
    switch (type) {
      case NotificationType.CONVERSION_ERROR:
        return (
          <span
            className="material-icons text-danger"
            style={{ fontSize: "20px" }}
          >
            error
          </span>
        );
      case NotificationType.CONVERSION_SUCCESS:
        return (
          <span
            className="material-icons text-success"
            style={{ fontSize: "20px" }}
          >
            check_circle
          </span>
        );
      default:
        // This should not happen since we filter notifications
        return (
          <span
            className="material-icons text-primary"
            style={{ fontSize: "20px" }}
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

  const formatNotificationTime = (dateString: string) => {
    return new Date(dateString).toLocaleString();
  };

  const totalPages = Math.ceil(totalCount / itemsPerPage);

  return (
    <div className="container mx-auto p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">{t("title")}</h1>
        <Button variant="light" onPress={() => router.back()}>
          {t("back", { ns: "common" })}
        </Button>
      </div>

      {/* Filters */}
      <div className="flex gap-4 mb-6">
        <Select
          className="max-w-xs"
          label={t("status", { ns: "common" })}
          placeholder={t("selectOption", { ns: "common" })}
          selectedKeys={statusFilter ? [statusFilter] : []}
          onSelectionChange={(keys) => {
            const selected = Array.from(keys)[0] as NotificationStatus | "";

            setStatusFilter(selected);
            setCurrentPage(1);
          }}
        >
          <SelectItem key="">{t("all", { ns: "common" })}</SelectItem>
          <SelectItem key={NotificationStatus.UNREAD}>
            {t("unread", { ns: "common" })}
          </SelectItem>
          <SelectItem key={NotificationStatus.READ}>
            {t("read", { ns: "common" })}
          </SelectItem>
        </Select>

        <Select
          className="max-w-xs"
          label={t("type", { ns: "common" })}
          placeholder={t("selectOption", { ns: "common" })}
          selectedKeys={typeFilter ? [typeFilter] : []}
          onSelectionChange={(keys) => {
            const selected = Array.from(keys)[0] as NotificationType | "";

            setTypeFilter(selected);
            setCurrentPage(1);
          }}
        >
          <SelectItem key="">{t("all", { ns: "common" })}</SelectItem>
          <SelectItem key={NotificationType.CONVERSION_ERROR}>
            {t("conversionError")}
          </SelectItem>
          <SelectItem key={NotificationType.CONVERSION_SUCCESS}>
            {t("conversionSuccess")}
          </SelectItem>
        </Select>
      </div>

      {/* Notifications List */}
      {loading ? (
        <div className="flex justify-center py-8">
          <Spinner size="lg" />
        </div>
      ) : notifications.length === 0 ? (
        <Card>
          <CardBody className="text-center py-8">
            <p className="text-gray-500">{t("noNotifications")}</p>
          </CardBody>
        </Card>
      ) : (
        <div className="space-y-4">
          {notifications.map((notification: Notification) => (
            <Card
              key={notification.id}
              isPressable
              className={`cursor-pointer hover:shadow-md transition-shadow ${
                notification.status === NotificationStatus.UNREAD
                  ? "border-l-4 border-l-primary bg-primary-50"
                  : ""
              }`}
              onPress={() => handleNotificationClick(notification)}
            >
              <CardBody className="p-4">
                <div className="flex gap-4">
                  <div className="flex-shrink-0 mt-1">
                    {getNotificationIcon(notification.type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex justify-between items-start gap-4">
                      <div className="flex-1">
                        <h3
                          className={`text-lg font-medium ${
                            notification.status === NotificationStatus.UNREAD
                              ? "text-foreground"
                              : "text-foreground-600"
                          }`}
                        >
                          {getNotificationTitle(notification)}
                        </h3>
                        <p className="text-foreground-600 mt-1">
                          {getNotificationMessage(notification)}
                        </p>
                        {/* {notification.error_details && (
                          <details className="mt-2">
                            <summary className="text-sm text-foreground-500 cursor-pointer">
                              {t("errorDetails")}
                            </summary>
                            <pre className="text-xs text-foreground-400 mt-1 whitespace-pre-wrap">
                              {notification.error_details}
                            </pre>
                          </details>
                        )} */}
                      </div>
                      <div className="text-right flex-shrink-0">
                        <p className="text-sm text-foreground-400">
                          {formatNotificationTime(notification.created_at)}
                        </p>
                        {notification.status === NotificationStatus.UNREAD && (
                          <div className="w-3 h-3 bg-primary rounded-full mt-2 ml-auto" />
                        )}
                      </div>
                    </div>
                  </div>
                </div>
              </CardBody>
            </Card>
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex justify-center mt-8">
          <Pagination
            showControls
            page={currentPage}
            total={totalPages}
            onChange={setCurrentPage}
          />
        </div>
      )}
    </div>
  );
}
