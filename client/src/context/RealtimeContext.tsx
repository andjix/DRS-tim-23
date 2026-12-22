import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import { API_URL } from '../api/client'
import type { RealtimeEvents, RealtimeEventType, RealtimeMessage } from '../types/realtime'
import { useAuth } from './AuthContext'

const RECONNECT_MS = 3000
// The Engine closes with this code when the token is not valid anymore or the role has changed.
const CLOSE_POLICY_VIOLATION = 1008

type Handler = (data: unknown) => void

type RealtimeContextValue = {
  connected: boolean
  // Calls the handler for every event of the type; returns the function that stops it.
  subscribe: <K extends RealtimeEventType>(type: K, handler: (data: RealtimeEvents[K]) => void) => () => void
}

const RealtimeContext = createContext<RealtimeContextValue | null>(null)

// http://host:5000 -> ws://host:5000/ws (and https -> wss).
function socketUrl(token: string): string {
  return `${API_URL.replace(/^http/, 'ws')}/ws?token=${encodeURIComponent(token)}`
}

// One WebSocket for the whole application, open while somebody is logged in.
export function RealtimeProvider({ children }: { children: ReactNode }) {
  const { token, refreshRole } = useAuth()
  const [connected, setConnected] = useState(false)
  const handlers = useRef(new Map<string, Set<Handler>>())

  // The newest refreshRole, so its change does not close and open the socket again.
  const refreshRoleRef = useRef(refreshRole)
  useEffect(() => {
    refreshRoleRef.current = refreshRole
  }, [refreshRole])

  useEffect(() => {
    if (token === null) {
      return
    }
    let stopped = false
    let socket: WebSocket | null = null
    let timer: number | undefined

    function connect(currentToken: string) {
      socket = new WebSocket(socketUrl(currentToken))
      socket.onopen = () => {
        if (!stopped) {
          setConnected(true)
        }
      }
      socket.onmessage = (event: MessageEvent<string>) => {
        if (stopped) {
          return
        }
        const message = JSON.parse(event.data) as RealtimeMessage
        handlers.current.get(message.type)?.forEach((handler) => handler(message.data))
      }
      socket.onclose = (event) => {
        if (stopped) {
          return
        }
        setConnected(false)
        if (event.code === CLOSE_POLICY_VIOLATION) {
          // A new token opens a new socket; if the login has expired, the 401 logs the user out.
          refreshRoleRef.current().catch(() => undefined)
          return
        }
        // The Engine or the network is down: try again.
        timer = window.setTimeout(() => connect(currentToken), RECONNECT_MS)
      }
    }

    connect(token)
    return () => {
      stopped = true
      window.clearTimeout(timer)
      socket?.close()
      setConnected(false)
    }
  }, [token])

  const subscribe = useCallback<RealtimeContextValue['subscribe']>((type, handler) => {
    const all = handlers.current
    const saved = handler as Handler
    const ofType = all.get(type) ?? new Set<Handler>()
    ofType.add(saved)
    all.set(type, ofType)
    return () => {
      ofType.delete(saved)
    }
  }, [])

  const value = useMemo(() => ({ connected, subscribe }), [connected, subscribe])

  return <RealtimeContext value={value}>{children}</RealtimeContext>
}

// The hook stays next to its provider; the rule only affects hot reload during development.
// oxlint-disable-next-line react/only-export-components
export function useRealtime(): RealtimeContextValue {
  const value = useContext(RealtimeContext)
  if (value === null) {
    throw new Error('useRealtime must be used inside RealtimeProvider')
  }
  return value
}
