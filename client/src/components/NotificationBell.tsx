import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { getNotifications, markAllNotificationsRead, markNotificationRead } from '../api/notifications'
import { useRealtime } from '../context/RealtimeContext'
import type { NotificationList, UserNotification } from '../types/notification'

const TOAST_MS = 8000

// Bell in the navigation: number of unread notifications, the list and a short message for a new one.
export default function NotificationBell() {
  const { connected, subscribe } = useRealtime()
  const navigate = useNavigate()
  const [data, setData] = useState<NotificationList | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [open, setOpen] = useState(false)
  const [toast, setToast] = useState<UserNotification | null>(null)
  // Every change of this number loads the list again.
  const [version, setVersion] = useState(0)
  const container = useRef<HTMLDivElement>(null)

  // Runs also when the connection opens, to get the notifications sent while it was closed.
  useEffect(() => {
    let ignore = false
    getNotifications()
      .then((result) => {
        if (!ignore) {
          setData(result)
          setError(null)
        }
      })
      .catch(() => {
        if (!ignore) {
          setError('Obaveštenja ne mogu da se učitaju')
        }
      })
    // A newer request makes the answer of this one useless.
    return () => {
      ignore = true
    }
  }, [connected, version])

  // A new notification: the list and the number come from the Engine, so they are always correct.
  useEffect(
    () =>
      subscribe('notification_created', (notification) => {
        // The decision about the author role has its own event (below) and message (RoleDecisionNotice).
        if (notification.type !== 'role_request_decided') {
          setVersion((current) => current + 1)
          setToast(notification)
        }
      }),
    [subscribe],
  )

  // After an approval the browser gets a new token and the old one stops working, so a request
  // sent now could log the user out. The new connection loads the list by itself.
  useEffect(
    () =>
      subscribe('role_request_decided', (request) => {
        if (request.status === 'rejected') {
          setVersion((current) => current + 1)
        }
      }),
    [subscribe],
  )

  useEffect(() => {
    if (toast === null) {
      return
    }
    const timer = window.setTimeout(() => setToast(null), TOAST_MS)
    return () => window.clearTimeout(timer)
  }, [toast])

  // A click outside of the list or Escape closes it.
  useEffect(() => {
    if (!open) {
      return
    }
    const handleClick = (event: MouseEvent) => {
      if (!container.current?.contains(event.target as Node)) {
        setOpen(false)
      }
    }
    const handleKey = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    document.addEventListener('keydown', handleKey)
    return () => {
      document.removeEventListener('mousedown', handleClick)
      document.removeEventListener('keydown', handleKey)
    }
  }, [open])

  function handleToggle() {
    if (!open) {
      // The list may have been read in another tab.
      setVersion((current) => current + 1)
    }
    setOpen(!open)
  }

  async function runAction(action: () => Promise<unknown>) {
    try {
      await action()
      setVersion((current) => current + 1)
    } catch {
      setError('Obaveštenje nije označeno kao pročitano')
    }
  }

  function handleSelect(notification: UserNotification) {
    if (!notification.is_read) {
      void runAction(() => markNotificationRead(notification.id))
    }
    if (notification.trail_id !== null) {
      setOpen(false)
      navigate(`/trails/${notification.trail_id}`)
    }
  }

  const unread = data?.unread_count ?? 0

  return (
    <div className="bell" ref={container}>
      <button
        type="button"
        className="bell-button"
        onClick={handleToggle}
        aria-expanded={open}
        aria-label={`Obaveštenja, nepročitanih: ${unread}`}
      >
        🔔{unread > 0 && <span className="bell-count">{unread > 99 ? '99+' : unread}</span>}
      </button>

      {open && (
        <div className="bell-panel">
          <div className="page-header">
            <strong>Obaveštenja</strong>
            {unread > 0 && (
              <button type="button" onClick={() => void runAction(markAllNotificationsRead)}>
                Označi sve kao pročitano
              </button>
            )}
          </div>
          {error !== null && <p className="error">{error}</p>}
          {data === null && error === null && <p>Učitavam…</p>}
          {data !== null && data.items.length === 0 && <p className="muted">Nemate obaveštenja.</p>}
          {data !== null && data.items.length > 0 && (
            <ul>
              {data.items.map((item) => (
                <li key={item.id}>
                  <button
                    type="button"
                    className={item.is_read ? 'bell-item' : 'bell-item unread'}
                    onClick={() => handleSelect(item)}
                  >
                    <strong>{item.title}</strong>
                    <span>{item.message}</span>
                    <span className="muted">{new Date(item.created_at).toLocaleString('sr-Latn-RS')}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}

      {toast !== null && (
        <div className="toast" role="status">
          <strong>{toast.title}</strong>
          <p>{toast.message}</p>
          <button type="button" onClick={() => setToast(null)}>
            U redu
          </button>
        </div>
      )}
    </div>
  )
}
