import { useEffect, useState } from 'react'
import { useAuth } from '../context/AuthContext'
import { useRealtime } from '../context/RealtimeContext'
import type { RoleRequest } from '../types/roleRequest'

// Shows the admin's decision on any page, at the moment it is made.
export default function RoleDecisionNotice() {
  const { refreshRole } = useAuth()
  const { subscribe } = useRealtime()
  const [decision, setDecision] = useState<RoleRequest | null>(null)

  useEffect(
    () =>
      subscribe('role_request_decided', (request) => {
        setDecision(request)
        if (request.status === 'approved') {
          // New token with the author role; the navigation and the pages change by themselves.
          refreshRole().catch(() => undefined)
        }
      }),
    [subscribe, refreshRole],
  )

  if (decision === null) {
    return null
  }

  return (
    <div className="comment" role="status">
      {decision.status === 'approved' ? (
        <p>Vaš zahtev je odobren. Sada ste autor i možete da objavljujete staze.</p>
      ) : (
        <p>
          Vaš zahtev za ulogu autora je odbijen. Razlog: <strong>{decision.rejection_reason}</strong>
        </p>
      )}
      <button type="button" onClick={() => setDecision(null)}>
        U redu
      </button>
    </div>
  )
}
