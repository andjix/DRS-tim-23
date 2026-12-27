import type { Role, User } from '../types/user'
import { apiFetch } from './client'

// Calls of the admin routes on the Engine (/api/admin...).

export type UserPage = {
    items: User[]
    page: number
    pages: number
    total: number
}

export function getUsers(search: string, role: Role | '', page: number): Promise<UserPage> {
    const params = new URLSearchParams({ search, role, page: String(page) })
    return apiFetch<UserPage>(`/api/admin/users?${params.toString()}`)
}

export function deleteUser(id: number): Promise<void> {
    return apiFetch<void>(`/api/admin/users/${id}`, { method: 'DELETE' })
}

export type AdminStats = {
    users: number
    hikers: number
    authors: number
    trails: number
    crossings: number
}

export function getStats(): Promise<AdminStats> {
    return apiFetch<AdminStats>('/api/admin/stats')
}