import { useEffect, useState } from 'react'
import { getPopularTrails } from '../api/trails'
import type { PopularTrailList } from '../types/trail'
import TrailCard from './TrailCard'

// Most popular trails, the best rated first. It loads on its own, so an error here does not affect the page.
export default function PopularTrails() {
  const [data, setData] = useState<PopularTrailList | null>(null)
  const [failed, setFailed] = useState(false)

  useEffect(() => {
    let ignore = false
    getPopularTrails()
      .then((result) => {
        if (!ignore) {
          setData(result)
        }
      })
      .catch(() => {
        if (!ignore) {
          setFailed(true)
        }
      })
    return () => {
      ignore = true
    }
  }, [])

  return (
    <section>
      <h3>Najpopularnije staze</h3>
      {failed && <p className="error">Najpopularnije staze ne mogu da se učitaju</p>}
      {!failed && data === null && <p>Učitavam…</p>}
      {data !== null && data.items.length === 0 && <p className="muted">Još nema ocenjenih staza.</p>}
      {data !== null && data.items.length > 0 && (
        <>
          <div className="cards">
            {data.items.map((trail) => (
              <TrailCard key={trail.id} trail={trail} />
            ))}
          </div>
          <p className="muted">Izvor: {data.cached ? 'keš' : 'baza'}</p>
        </>
      )}
    </section>
  )
}
