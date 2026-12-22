// Types that mirror RoleRequest.to_dict() and to_admin_dict() on the Engine.

export type RoleRequestStatus = 'pending' | 'approved' | 'rejected'

// What the user sees about their own request.
export type RoleRequest = {
  id: number
  status: RoleRequestStatus
  rejection_reason: string | null
  created_at: string
  decided_at: string | null
}

// The admin also sees who sent the request.
export type AdminRoleRequest = RoleRequest & {
  user: {
    id: number
    first_name: string
    last_name: string
    email: string
  }
}

export const STATUS_LABELS: Record<RoleRequestStatus, string> = {
  pending: 'Na čekanju',
  approved: 'Odobren',
  rejected: 'Odbijen',
}
