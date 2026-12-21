import type { AuthResult, RegisterInput, User } from '../types/user'
import { apiFetch } from './client'

// Calls of the auth routes on the Engine (/api/auth...).

export function login(email: string, password: string): Promise<AuthResult> {
  return apiFetch<AuthResult>('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) })
}

export function register(data: RegisterInput): Promise<User> {
  return apiFetch<User>('/api/auth/register', { method: 'POST', body: JSON.stringify(data) })
}

export function logout(): Promise<void> {
  return apiFetch<void>('/api/auth/logout', { method: 'POST' })
}

// New token with the role from the database (after the admin changes the role).
export function refreshRole(): Promise<AuthResult> {
  return apiFetch<AuthResult>('/api/auth/refresh-role', { method: 'POST' })
}
