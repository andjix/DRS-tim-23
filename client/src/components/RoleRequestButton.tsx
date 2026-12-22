import { useEffect, useState } from 'react'
import { ApiError } from '../api/client'
import { createRoleRequest, getMyRoleRequest } from '../api/roleRequests'
import { useAuth } from '../context/AuthContext'
import { useRealtime } from '../context/RealtimeContext'
import type { RoleRequest } from '../types/roleRequest'

// Request for the author role: the button, the status and the rejection reason.
// Shows nothing to authors and admins, so it can stand on any page (e.g. on the profile).
export default function RoleRequestButton() {
  const { hasRole, refreshRole } = useAuth()
  const { subscribe } = useRealtime()
  const isHiker = hasRole('hiker')
  // undefined = still loading, null = no request was ever sent.
  const [request, setRequest] = useState<RoleRequest | null | undefined>(undefined)
  const [error, setError] = useState<string | null>(null)
  const [sending, setSending] = useState(false)

  useEffect(() => {
    if (!isHiker) {
      return
    }
    let ignore = false

    async function load() {
      try {
        const latest = await getMyRoleRequest()
        if (ignore) {
          return
        }
        if (latest?.status === 'approved') {
          // The admin approved it, but this browser still has the old role: take a new token.
          await refreshRole()
          return
        }
        setRequest(latest)
      } catch {
        if (!ignore) {
          setError('Status zahteva ne može da se učita')
        }
      }
    }

    void load()
    return () => {
      ignore = true
    }
  }, [isHiker, refreshRole])

  // The decision comes live; the new role after an approval is taken by RoleDecisionNotice.
  useEffect(
    () =>
      subscribe('role_request_decided', (decided) => {
        if (decided.status === 'rejected') {
          setRequest(decided)
        }
      }),
    [subscribe],
  )

  async function handleSend() {
    setSending(true)
    setError(null)
    try {
      setRequest(await createRoleRequest())
    } catch (reason) {
      setError(reason instanceof ApiError ? reason.message : 'Zahtev nije poslat, pokušajte ponovo')
    } finally {
      setSending(false)
    }
  }

  if (!isHiker) {
    return null
  }

  return (
    <section>
      {request === undefined && error === null && <p>Učitavam…</p>}
      {request?.status === 'pending' && (
        <p role="status">
          Zahtev je poslat {new Date(request.created_at).toLocaleString('sr-Latn-RS')} i čeka odluku administratora.
        </p>
      )}
      {request?.status === 'rejected' && (
        <p>
          Prethodni zahtev je odbijen. Razlog: <strong>{request.rejection_reason}</strong>
        </p>
      )}
      {(request === null || request?.status === 'rejected') && (
        <button type="button" onClick={handleSend} disabled={sending}>
          {sending ? 'Šaljem…' : request === null ? 'Pošalji zahtev' : 'Pošalji novi zahtev'}
        </button>
      )}
      {error !== null && <p className="error">{error}</p>}
    </section>
  )
}
