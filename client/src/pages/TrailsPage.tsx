import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { getTrails } from '../api/trails'
import PopularTrails from '../components/PopularTrails'
import TrailCard from '../components/TrailCard'
import { useAuth } from '../context/AuthContext'
import type { TrailPage } from '../types/trail'

// List of all trails as cards, 12 per page.
export default function TrailsPage() {
  const { hasRole } = useAuth()
  const [searchParams, setSearchParams] = useSearchParams()
  const page = Math.max(1, Number(searchParams.get('page')) || 1)
  const [data, setData] = useState<TrailPage | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getTrails(page)
      .then((result) => {
        if (!ignore) {
          setData(result)
          setError(null)
        }
      })
      .catch(() => {
        if (!ignore) {
          setError('Staze trenutno ne mogu da se učitaju')
        }
      })
    // A newer request (another page) makes the answer of this one useless.
    return () => {
      ignore = true
    }
  }, [page])

  return (
    <>
      <div className="page-header">
        <h2>Planinarske staze</h2>
        {hasRole('author') && (
          <Link to="/trails/new" className="button">
            Nova staza
          </Link>
        )}
      </div>

      {/* Only on the first page, so the other pages show just the list. */}
      {page === 1 && <PopularTrails />}

      <h3>Sve staze</h3>
      {/* TODO (Ranković): <TrailFilters /> - search and filters. */}

      {error !== null && <p className="error">{error}</p>}
      {data === null && error === null && <p>Učitavam staze…</p>}
      {data !== null && data.items.length === 0 && <p className="muted">Još nema nijedne staze.</p>}

      {data !== null && (
        <>
          <div className="cards">
            {data.items.map((trail) => (
              <TrailCard key={trail.id} trail={trail} />
            ))}
          </div>

          {data.pages > 1 && (
            <div className="pagination">
              <button
                type="button"
                disabled={page <= 1}
                onClick={() => setSearchParams({ page: String(page - 1) })}
              >
                Prethodna
              </button>
              <span>
                Strana {data.page} od {data.pages}
              </span>
              <button
                type="button"
                disabled={page >= data.pages}
                onClick={() => setSearchParams({ page: String(page + 1) })}
              >
                Sledeća
              </button>
            </div>
          )}
        </>
      )}
    </>
  )
}
