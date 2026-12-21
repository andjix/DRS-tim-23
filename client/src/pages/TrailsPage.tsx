import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { API_URL, getToken } from '../api/client'
import { getTrails } from '../api/trails'
import StarRating from '../components/StarRating'
import { DIFFICULTY_LABELS, formatDuration, type TrailPage } from '../types/trail'

// List of all trails as cards, 12 per page.
export default function TrailsPage() {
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
        {/* TODO (Ranković, AuthContext): show only when hasRole('author'). */}
        {getToken() !== null && (
          <Link to="/trails/new" className="button">
            Nova staza
          </Link>
        )}
      </div>

      {/* TODO (Rodić): <TrailFilters /> - search and filters. */}

      {error !== null && <p className="error">{error}</p>}
      {data === null && error === null && <p>Učitavam staze…</p>}
      {data !== null && data.items.length === 0 && <p className="muted">Još nema nijedne staze.</p>}

      {data !== null && (
        <>
          <div className="cards">
            {data.items.map((trail) => (
              <Link key={trail.id} to={`/trails/${trail.id}`} className="card">
                {trail.image_url !== null && (
                  <img src={`${API_URL}${trail.image_url}`} alt={trail.name} className="card-image" />
                )}
                <h3>{trail.name}</h3>
                <p className="muted">
                  {trail.mountain_range} · {DIFFICULTY_LABELS[trail.difficulty]}
                </p>
                <p>
                  {trail.length_km} km · {trail.highest_point_m} m ·{' '}
                  {formatDuration(trail.estimated_duration_min)}
                </p>
                <p>
                  <StarRating value={trail.avg_rating} />{' '}
                  {trail.avg_rating === null ? 'bez ocene' : `${trail.avg_rating} (${trail.ratings_count})`}
                </p>
                <small className="muted">
                  Autor: {trail.author.first_name} {trail.author.last_name}
                </small>
              </Link>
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
