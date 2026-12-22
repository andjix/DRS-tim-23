import { useCallback, useEffect, useState } from 'react'
import { getRoleRequests } from '../../api/roleRequests'
import RoleRequestCard from '../../components/RoleRequestCard'
import { useRealtime } from '../../context/RealtimeContext'
import type { AdminRoleRequest } from '../../types/roleRequest'

const LOAD_ERROR = 'Zahtevi ne mogu da se učitaju'

// Requests for the author role: pending ones first, decided ones below (the route is protected in App.tsx).
// New requests appear by themselves (WebSocket event role_request_created).
export default function RoleRequestsPage() {
  const { connected, subscribe } = useRealtime()
  const [requests, setRequests] = useState<AdminRoleRequest[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  // Runs again when the connection opens, to get the requests sent while it was closed.
  useEffect(() => {
    let ignore = false
    getRoleRequests()
      .then((result) => {
        if (!ignore) {
          setRequests(result)
          setError(null)
        }
      })
      .catch(() => {
        if (!ignore) {
          setError(LOAD_ERROR)
        }
      })
    return () => {
      ignore = true
    }
  }, [connected])

  useEffect(
    () =>
      subscribe('role_request_created', (created) => {
        // The same request may already be in the list if it was loaded at the same moment.
        setRequests((current) =>
          current === null || current.some((item) => item.id === created.id) ? current : [created, ...current],
        )
      }),
    [subscribe],
  )

  const handleDecided = useCallback((decided: AdminRoleRequest) => {
    setError(null)
    setRequests((current) => current?.map((item) => (item.id === decided.id ? decided : item)) ?? null)
  }, [])

  const handleOutdated = useCallback(async (message: string) => {
    setError(message)
    try {
      setRequests(await getRoleRequests())
    } catch {
      setError(LOAD_ERROR)
    }
  }, [])

  function renderList(items: AdminRoleRequest[]) {
    return (
      <ul className="comments">
        {items.map((item) => (
          <RoleRequestCard key={item.id} request={item} onDecided={handleDecided} onOutdated={handleOutdated} />
        ))}
      </ul>
    )
  }

  const pending = requests?.filter((item) => item.status === 'pending') ?? []
  const decided = requests?.filter((item) => item.status !== 'pending') ?? []

  return (
    <>
      <h2>Zahtevi za ulogu autora</h2>
      <p className="muted">{connected ? 'Novi zahtevi stižu uživo.' : 'Nema veze uživo, povezujem se…'}</p>
      {error !== null && <p className="error">{error}</p>}
      {requests === null && error === null && <p>Učitavam…</p>}
      {requests !== null && (
        <>
          <h3>Na čekanju ({pending.length})</h3>
          {pending.length === 0 ? <p className="muted">Nema zahteva koji čekaju odluku.</p> : renderList(pending)}
          {decided.length > 0 && (
            <>
              <h3>Rešeni</h3>
              {renderList(decided)}
            </>
          )}
        </>
      )}
    </>
  )
}
