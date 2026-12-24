import type { NotificationList, UserNotification } from '../types/notification'
import { apiFetch } from './client'

// Calls of the notification routes on the Engine.

export function getNotifications(): Promise<NotificationList> {
  return apiFetch<NotificationList>('/api/notifications')
}

export function markNotificationRead(id: number): Promise<UserNotification> {
  return apiFetch<UserNotification>(`/api/notifications/${id}/read`, { method: 'POST' })
}

export function markAllNotificationsRead(): Promise<void> {
  return apiFetch<void>('/api/notifications/read-all', { method: 'POST' })
}
