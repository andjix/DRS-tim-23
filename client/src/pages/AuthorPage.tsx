import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getAuthor } from '../api/authors'
import { API_URL, ApiError } from '../api/client'
import StarRating from '../components/StarRating'
import TrailCard from '../components/TrailCard'
import type { AuthorProfile } from '../types/author'

// The Engine sends UTC without the "Z", so it is added before the date is shown in local time.
function formatJoinDate(createdAt: string): string {
  return new Date(`${createdAt}Z`).toLocaleDateString('sr-Latn-RS')
}

// Public page of one author: basic data, statistics and all published trails.
export default function AuthorPage() {
  const authorId = Number(useParams().id)
  const [author, setAuthor] = useState<AuthorProfile | null>(null)
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    let ignore = false
    getAuthor(authorId)
      .then((result) => {
        if (!ignore) {
          setAuthor(result)
          setError(null)
        }
      })
      .catch((reason) => {
        if (!ignore) {
          setError(
            reason instanceof ApiError && reason.status === 404 ? 'Autor ne postoji' : 'Profil autora ne može da se učita',
          )
        }
      })
    return () => {
      ignore = true
    }
  }, [authorId])

  if (error !== null) {
    return (
      <>
        <p className="error">{error}</p>
        <Link to="/trails">Nazad na staze</Link>
      </>
    )
  }
  if (author === null) {
    return <p>Učitavam profil autora…</p>
  }

  const fullName = `${author.first_name} ${author.last_name}`

  return (
    <>
      <Link to="/trails">← Sve staze</Link>
      <div className="author-header">
        {author.image_url !== null && (
          <img src={`${API_URL}${author.image_url}`} alt={fullName} className="author-image" />
        )}
        <div>
          <h2>{fullName}</h2>
          <dl className="facts">
            <dt>Na platformi od</dt>
            <dd>{formatJoinDate(author.created_at)}</dd>
            <dt>Broj staza</dt>
            <dd>{author.trails_count}</dd>
            <dt>Prosečna ocena</dt>
            <dd>
              <StarRating value={author.avg_rating} />{' '}
              {author.avg_rating === null
                ? 'bez ocene'
                : `${author.avg_rating.toFixed(2)} (broj ocena: ${author.ratings_count})`}
            </dd>
            {/* TODO [P] (Jeftić): highest climbed peak, when the crossings are on main. */}
          </dl>
        </div>
      </div>

      <h3>Objavljene staze</h3>
      {author.trails.length === 0 && <p className="muted">Autor još nije objavio nijednu stazu.</p>}
      <div className="cards">
        {author.trails.map((trail) => (
          <TrailCard key={trail.id} trail={trail} />
        ))}
      </div>
    </>
  )
}
