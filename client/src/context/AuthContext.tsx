import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import * as authApi from '../api/auth'
import { getToken, setToken, setUnauthorizedHandler } from '../api/client'
import type { AuthResult, Role, User } from '../types/user'

// The user is saved next to the token, so the login survives a page refresh.
const USER_KEY = 'user'

type Session = {
  token: string
  user: User
}

type AuthContextValue = {
  // Both are null when nobody is logged in.
  user: User | null
  token: string | null
  login: (email: string, password: string) => Promise<User>
  logout: () => Promise<void>
  refreshRole: () => Promise<User>
  hasRole: (...roles: Role[]) => boolean
}

const AuthContext = createContext<AuthContextValue | null>(null)

function readSession(): Session | null {
  const token = getToken()
  const savedUser = localStorage.getItem(USER_KEY)
  if (token === null || savedUser === null) {
    return null
  }
  try {
    return { token, user: JSON.parse(savedUser) as User }
  } catch {
    return null
  }
}

function writeSession(session: Session | null): void {
  setToken(session === null ? null : session.token)
  if (session === null) {
    localStorage.removeItem(USER_KEY)
  } else {
    localStorage.setItem(USER_KEY, JSON.stringify(session.user))
  }
}

// Reads the session on start. A token without a user (or the opposite) is not a valid session.
function loadSession(): Session | null {
  const session = readSession()
  if (session === null) {
    writeSession(null)
  }
  return session
}

// Keeps the logged-in user for the whole application; pages read it with useAuth().
export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<Session | null>(loadSession)

  const saveSession = useCallback((next: Session | null) => {
    writeSession(next)
    setSession(next)
  }, [])

  useEffect(() => {
    // The Engine rejected the token (expired or logged out).
    setUnauthorizedHandler(() => saveSession(null))
    return () => setUnauthorizedHandler(null)
  }, [saveSession])

  useEffect(() => {
    // The browser sends "storage" when another tab logs in or out.
    const syncTabs = () => setSession(readSession())
    window.addEventListener('storage', syncTabs)
    return () => window.removeEventListener('storage', syncTabs)
  }, [])

  const value = useMemo<AuthContextValue>(() => {
    function startSession(result: AuthResult): User {
      saveSession({ token: result.token, user: result.user })
      return result.user
    }

    return {
      user: session?.user ?? null,
      token: session?.token ?? null,
      // Errors (wrong password, blocked account) go to the page that called login().
      login: async (email, password) => startSession(await authApi.login(email, password)),
      logout: async () => {
        try {
          await authApi.logout()
        } catch {
          // The user is logged out in the browser even if the Engine is not available.
        } finally {
          saveSession(null)
        }
      },
      refreshRole: async () => startSession(await authApi.refreshRole()),
      hasRole: (...roles) => session !== null && roles.includes(session.user.role),
    }
  }, [session, saveSession])

  return <AuthContext value={value}>{children}</AuthContext>
}

// The hook stays next to its provider; the rule only affects hot reload during development.
// oxlint-disable-next-line react/only-export-components
export function useAuth(): AuthContextValue {
  const value = useContext(AuthContext)
  if (value === null) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return value
}
