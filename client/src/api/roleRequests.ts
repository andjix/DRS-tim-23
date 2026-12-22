import type { AdminRoleRequest } from '../types/roleRequest'
import { apiFetch } from './client'

// Calls of the role request routes on the Engine.

export function getRoleRequests(): Promise<AdminRoleRequest[]> {
  return apiFetch<AdminRoleRequest[]>('/api/admin/role-requests')
}

export function approveRoleRequest(id: number): Promise<AdminRoleRequest> {
  return apiFetch<AdminRoleRequest>(`/api/admin/role-requests/${id}/approve`, { method: 'POST' })
}

export function rejectRoleRequest(id: number, reason: string): Promise<AdminRoleRequest> {
  return apiFetch<AdminRoleRequest>(`/api/admin/role-requests/${id}/reject`, {
    method: 'POST',
    body: JSON.stringify({ reason }),
  })
}
