import type { ApiErrorBody } from '../types/api'

export const API_URL = import.meta.env.VITE_API_URL

const TOKEN_KEY = 'token'

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY)
}

export function setToken(token: string | null): void {
  if (token === null) {
    localStorage.removeItem(TOKEN_KEY)
  } else {
    localStorage.setItem(TOKEN_KEY, token)
  }
}

// Called when the Engine rejects the saved token; AuthContext registers its own function here.
let onUnauthorized: (() => void) | null = null

export function setUnauthorizedHandler(handler: (() => void) | null): void {
  onUnauthorized = handler
}

export class ApiError extends Error {
  status: number
  // Message for each wrong form field; empty when the error is not about the fields.
  details: Record<string, string>
  attemptsLeft: number | null
  retryAfter: number | null

  constructor(status: number, body: ApiErrorBody | null) {
    super(body?.error ?? `Greška ${status}`)
    this.status = status
    this.details = body?.details ?? {}
    this.attemptsLeft = body?.attempts_left ?? null
    this.retryAfter = body?.retry_after ?? null
  }
}

// Common part of all Engine calls: adds the JWT and turns error bodies into ApiError.
async function sendRequest(path: string, options: RequestInit): Promise<Response> {
  const headers = new Headers(options.headers)
  const token = getToken()
  if (token !== null) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  // FormData (image upload) sets its own Content-Type.
  if (options.body !== undefined && !(options.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(`${API_URL}${path}`, { ...options, headers })
  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null
    // Expired or logged out token: forget it. A 401 without a token is only a wrong password.
    // The comparison skips late answers to an old token, so they do not log out a new session.
    if (response.status === 401 && token !== null && token === getToken()) {
      setToken(null)
      onUnauthorized?.()
    }
    throw new ApiError(response.status, body)
  }
  return response
}

// Engine calls that answer with JSON.
export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const response = await sendRequest(path, options)
  if (response.status === 204) {
    return undefined as T
  }
  return (await response.json()) as T
}

// Engine calls that answer with a file (e.g. PDF). A plain link cannot send the JWT header.
export async function apiFetchBlob(path: string, options: RequestInit = {}): Promise<Blob> {
  const response = await sendRequest(path, options)
  return response.blob()
}
