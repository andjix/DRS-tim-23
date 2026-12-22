import { useCallback, useEffect, useState } from 'react'
import { getRoleRequests } from '../../api/roleRequests'
import RoleRequestCard from '../../components/RoleRequestCard'
import type { AdminRoleRequest } from '../../types/roleRequest'

const LOAD_ERROR = 'Zahtevi ne mogu da se učitaju'

// Requests for the author role: pending ones first, decided ones below (the route is protected in App.tsx).
export default function RoleRequestsPage() {
  const [requests, setRequests] = useState<AdminRoleRequest[] | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getRoleRequests()
      .then((result) => {
        if (!ignore) {
          setRequests(result)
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
  }, [])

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
