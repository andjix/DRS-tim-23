export type NotificationType = 'role_request_decided' | 'crossing_created' | 'storm_warning'

// Mirrors Notification.to_dict() of the Engine ("Notification" is already a browser type).
export type UserNotification = {
  id: number
  type: NotificationType
  title: string
  message: string
  // null when the notification is not about a trail.
  trail_id: number | null
  is_read: boolean
  created_at: string
}

export type NotificationList = {
  items: UserNotification[]
  // All unread notifications, also those that are too old for the list.
  unread_count: number
}
