import type { UserNotification } from './notification'
import type { AdminRoleRequest, RoleRequest } from './roleRequest'

// Events the Engine sends over the WebSocket: type -> data. A new event is added here first.
export type RealtimeEvents = {
  role_request_created: AdminRoleRequest
  role_request_decided: RoleRequest
  // Every notification that is saved in the database; its kind is in data.type.
  notification_created: UserNotification
}

export type RealtimeEventType = keyof RealtimeEvents

// Message format of the Engine (app/websocket/events.py).
export type RealtimeMessage = {
  type: string
  data: unknown
  sent_at: string
}
