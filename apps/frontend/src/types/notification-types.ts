export enum NotificationType {
  CONVERSION_ERROR = "CONVERSION_ERROR",
  CONVERSION_SUCCESS = "CONVERSION_SUCCESS",
  SYSTEM_ERROR = "SYSTEM_ERROR",
  INFO = "INFO",
}

export enum NotificationStatus {
  UNREAD = "UNREAD",
  READ = "READ",
}

export interface Notification {
  id: string;
  job_id: string;
  generation_id: string;
  type: NotificationType;
  title: string;
  message: string;
  status: NotificationStatus;
  batch_number?: string;
  error_details?: string;
  actual_url?: string;
  created_at: string;
  updated_at: string;
  read_at?: string;
}

export interface NotificationListResponse {
  notifications: Notification[];
  total_count: number;
  unread_count: number;
  page: number;
  count_per_page: number;
}

export interface NotificationUpdateRequest {
  status?: NotificationStatus;
}

export interface NotificationMarkAsReadRequest {
  notification_ids: string[];
}

export interface NotificationMarkAsReadResponse {
  updated_count: number;
  message: string;
}

export interface UnreadCountResponse {
  unread_count: number;
}
